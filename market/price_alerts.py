"""Opt-in alerts for exact, dated local-price series; separate from newsletter."""
from dataclasses import dataclass
from datetime import timedelta, date
from decimal import Decimal
from hashlib import sha256
import json
import logging
from smtplib import SMTPException
from urllib.parse import urlencode

from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage, get_connection
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import F, Q
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html, format_html_join
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST, require_http_methods

from .models import NewsletterDispatchWindow, PriceAlertSubscription, PriceAlertDispatch
from .newsletter import newsletter_ready, token_page
from .price_alert_copy import COPY

log = logging.getLogger(__name__)
MAX_CONFIRM_AGE=timedelta(days=2)
RESEND_AFTER=timedelta(minutes=15)
GLOBAL_WINDOW=timedelta(minutes=1)
GLOBAL_LIMIT=8
PENDING_RETENTION=timedelta(days=7)
STATUS={"check","invalid","busy","unavailable"}

@dataclass(frozen=True)
class Quote:
    key: str
    label: str
    day: date
    value: Decimal
    currency: str
    url: str

def quote_key(*fields):
    # Stable identity, independent of price, date, translated label and FX.
    return sha256(json.dumps(fields,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def locale(value):
    return value if value in COPY else "en"

def _price_page(lang, suffix=""):
    return ("" if lang=="en" else "/"+lang)+"/prices/"+suffix

def _market_label(key,lang):
    from edition.localized import LOCALES
    names={"ir":"Iran","us":"United States","it":"Italy","spain":"Spain","greece":"Greece"}
    if lang=="en": return names[key]
    locale_terms=LOCALES[lang]
    if key in ("ir","spain","greece"):
        return locale_terms[{"ir":"iran","spain":"spain","greece":"greece"}[key]]
    from edition.shared_layout import UI
    from edition.harvest import HARVEST_COPY
    return HARVEST_COPY.get(lang,{}).get(names[key], UI.get(lang,{}).get(names[key],names[key]))

def _term(lang,value):
    if lang=="en": return value
    from edition.localized import LOCALES, VARIETIES
    from edition.shared_layout import UI
    # Public labels for unchanged source terminology; grade names are preserved
    # if they have no verified direct translation.
    extra={"Open shell":LOCALES[lang]["open"],"Closed shell":LOCALES[lang]["closed"],"Dried unripe pistachios":LOCALES[lang]["dried"]}
    if value=="Indicative selling rate":
        return {"fa":"نرخ فروش پیشنهادی","tr":"Gösterge satış fiyatı","ar":"سعر البيع الاسترشادي","ru":"Ориентировочная цена продажи","zh":"参考销售价","it":"Prezzo indicativo di vendita","de":"Indikativer Verkaufspreis"}[lang]
    return extra.get(value,VARIETIES.get(lang,{}).get(value,UI.get(lang,{}).get(value,value)))

def catalogue(lang="en"):
    """Read only published observations. Exact grade, basis, source and currency
    are part of the key. We never convert currencies to trigger alerts."""
    from edition import build
    from edition.market_trends import series_for
    from edition.turkey_dashboard import grouped,NAMES,normalized
    quotes={}
    def add(parts,label,day,value,currency,url):
        try:
            d=date.fromisoformat(day); v=Decimal(str(value))
        except (ValueError,TypeError,ArithmeticError):
            return
        if d>timezone.localdate() or not v.is_finite() or v<=0:
            return
        k=quote_key(*parts)
        q=Quote(k,label,d,v.quantize(Decimal("0.0001")),currency,url)
        if k not in quotes or quotes[k].day < d: quotes[k]=q
    for series, vals in grouped().items():
        r=vals[-1]; market, product, method=series
        # Original exchange labels identify an exact transaction series.
        label=NAMES[market]+" · "+r["product"]+(" · "+r["method"] if r.get("method") else "")
        add(("tr",market,product,method,"TRY","registered"),label,r["day"],r["mean"],"TRY",
            _price_page(lang,"nizip/")+"#turkey-exchange")
    for market,rows in build.market_rotation().items():
        if market not in ("ir","us","it"):
            continue
        for row in rows:
            _,_,day,basis,grade,_=row
            currency, points=series_for(market,row)
            if not points or points[-1][0]!=day: continue
            label=_market_label(market,lang)+" · "+" · ".join(_term(lang,v) for v in grade)+" · "+_term(lang,basis)
            add((market,basis,tuple(grade),currency),label,day,points[-1][1],currency,_price_page(lang)+"#"+{"ir":"iran","us":"us","it":"it"}[market])
    # Spain and Greece are only eligible as the precise quote series, not
    # substitutes for another region's exchange data. Explicit observation dates
    # are separately maintained; an FX fixing alone never advances a quote date.
    for market,rows,day in (("spain",build.SPAIN_QUOTES,build.SPAIN_OBSERVATION_DATE),
                            ("greece",build.GREECE_QUOTES,build.GREECE_OBSERVATION_DATE)):
        for place,product,amount in rows:
            if market=="greece":
                place,product=product,place
            label=_market_label(market,lang)+" · "+_term(lang,place)+" · "+_term(lang,product)
            add((market,place,product,"EUR","published quote"),label,day,amount,"EUR",_price_page(lang)+"#"+market)
    return quotes

def ready():
    return newsletter_ready()

def form_markup(request, lang, location="prices"):
    t=COPY[lang]; enabled=ready()
    feedback=request.GET.get("price_alert","")
    feedback=feedback if feedback in STATUS else ("" if enabled else "unavailable")
    disabled="" if enabled else "disabled"
    choices=sorted(catalogue(lang).values(), key=lambda q:q.label.casefold())
    if location=="nizip":
        choices=[q for q in choices if "#turkey-exchange" in q.url]
    opts=format_html_join("",'<option value="{}">{}</option>',((q.key,q.label) for q in choices))
    return format_html(
        '<section class="newsletter-signup newsletter-prices" id="price-alerts" aria-labelledby="price-alert-title">'
        '<h2 id="price-alert-title">{}</h2><p>{}</p>{}'
        '<form action="{}" method="post"><input type="hidden" name="csrfmiddlewaretoken" value="{}">'
        '<input type="hidden" name="lang" value="{}"><input type="hidden" name="location" value="{}">'
        '<div class="newsletter-fields"><label for="price-alert-series">{}</label>'
        '<select id="price-alert-series" name="series" required {}><option value="">{}</option>{}</select>'
        '<label for="price-alert-email">{}</label><div class="newsletter-line">'
        '<input id="price-alert-email" type="email" inputmode="email" name="email" autocomplete="email" maxlength="254" required dir="ltr" {}>'
        '<button type="submit" {}>{}</button></div></div>'
        '<label class="newsletter-consent"><input type="checkbox" name="consent" value="1" required {}>{}</label>'
        '<div hidden aria-hidden="true"><input name="organization" tabindex="-1" autocomplete="off"></div></form></section>',
        t["title"],t["intro"],format_html('<p class="newsletter-status" role="status">{}</p>',t[feedback]) if feedback else "",
        reverse("price_alert_subscribe"),get_token(request),lang,location,t["market_product"],disabled,t["selection"],opts,
        t["email"],disabled,disabled,t["subscribe"],disabled,t["consent"])

def redirect(lang, location, status):
    response=HttpResponse(status=303)
    response["Location"]=_price_page(lang,"nizip/" if location=="nizip" else "")+"?price_alert="+status+"#price-alerts"
    return response

def _link(member,action):
    claim={"id":member.pk,"ref":str(member.reference),"lang":member.language}
    token=signing.dumps(claim,salt=f"meverdi.price-alert.{action}.v1")
    return settings.SITE_URL+reverse("price_alert_"+action)+"?"+urlencode({"lang":member.language,"token":token})

def _mail(member,subject,body):
    with get_connection(backend=settings.NEWSLETTER_EMAIL_BACKEND,
        host=settings.NEWSLETTER_SMTP_HOST,port=settings.NEWSLETTER_SMTP_PORT,
        username=settings.NEWSLETTER_SMTP_USER,password=settings.NEWSLETTER_SMTP_PASSWORD,
        use_tls=not settings.NEWSLETTER_SMTP_SSL,use_ssl=settings.NEWSLETTER_SMTP_SSL,timeout=8) as connection:
        return EmailMessage(subject=subject,body=body,from_email=settings.NEWSLETTER_FROM,to=[member.email],
                            reply_to=["info@meverdi.com"],connection=connection).send(fail_silently=False)==1

def send_confirmation(member,quote):
    t=COPY[member.language]
    return _mail(member,t["mail_subject"],"\n\n".join((t["mail_intro"],quote.label,_link(member,"confirm"),t["mail_ignore"],t["unsubscribe_cta"]+"\n"+_link(member,"unsubscribe"))))

@require_POST
@csrf_protect
@never_cache
def subscribe(request):
    lang=locale(request.POST.get("lang")); location="nizip" if request.POST.get("location")=="nizip" else "prices"
    if not ready(): return redirect(lang,location,"unavailable")
    if request.POST.get("organization"): return redirect(lang,location,"check")
    email=request.POST.get("email","").strip().lower()
    key=request.POST.get("series","")[:64]
    quote=catalogue(lang).get(key)
    try:
        validate_email(email)
        if len(email)>254 or quote is None or request.POST.get("consent")!="1":
            raise ValidationError("Invalid price-alert subscription")
    except ValidationError:
        return redirect(lang,location,"invalid")
    now=timezone.now()
    with transaction.atomic():
        existing=PriceAlertSubscription.objects.filter(email=email,series_key=key).first()
        if existing and (existing.confirmed_at or (existing.confirmation_sent_at and existing.confirmation_sent_at>now-RESEND_AFTER)):
            return redirect(lang,location,"check")
        # Independent shared rate budget. Existing newsletter subscribers are
        # never selected or transferred into the price-alert table.
        NewsletterDispatchWindow.objects.get_or_create(pk=2,defaults={"started_at":now})
        rotated=NewsletterDispatchWindow.objects.filter(pk=2,started_at__lte=now-GLOBAL_WINDOW).update(started_at=now,sent=0)
        if rotated:
            PriceAlertSubscription.objects.filter(confirmed_at__isnull=True,requested_at__lt=now-PENDING_RETENTION).delete()
        if not NewsletterDispatchWindow.objects.filter(pk=2,sent__lt=GLOBAL_LIMIT).update(sent=F("sent")+1):
            return redirect(lang,location,"busy")
        member,_=PriceAlertSubscription.objects.get_or_create(email=email,series_key=key,defaults={"language":lang})
        claimed=PriceAlertSubscription.objects.filter(pk=member.pk,confirmed_at__isnull=True).filter(
            Q(confirmation_sent_at__isnull=True)|Q(confirmation_sent_at__lte=now-RESEND_AFTER)
        ).update(language=lang,requested_at=now,confirmation_sent_at=now)
    if not claimed: return redirect(lang,location,"check")
    member.language=lang
    try:
        if send_confirmation(member,quote): return redirect(lang,location,"check")
    except (SMTPException,OSError,ValueError) as exc:
        log.warning("Price alert confirmation failed (%s).",type(exc).__name__)
    PriceAlertSubscription.objects.filter(pk=member.pk,confirmed_at__isnull=True,confirmation_sent_at=now).update(confirmation_sent_at=None)
    return redirect(lang,location,"unavailable")

@require_http_methods(["GET","POST"])
@csrf_protect
@never_cache
def confirm(request):
    return handle_token(request,"confirm")

@require_http_methods(["GET","POST"])
@csrf_protect
@never_cache
def unsubscribe(request):
    return handle_token(request,"unsubscribe")

def handle_token(request,action):
    supplied=request.POST if request.method=="POST" else request.GET
    lang=locale(supplied.get("lang")); t=COPY[lang]
    token=supplied.get("token","")
    try:
        if not token or len(token)>500: raise signing.BadSignature()
        claim=signing.loads(token,salt=f"meverdi.price-alert.{action}.v1",max_age=MAX_CONFIRM_AGE if action=="confirm" else None)
        lang=locale(claim["lang"]); t=COPY[lang]
        query=PriceAlertSubscription.objects.filter(pk=claim["id"],reference=claim["ref"])
        member=query.first()
        if member is None: raise signing.BadSignature()
    except (signing.BadSignature,KeyError,TypeError,ValueError,ValidationError):
        return token_page(request,lang,t[action+"_title"],format_html("<p>{}</p>",t["invalid_link"]),400)
    quote=catalogue(lang).get(member.series_key)
    if action=="confirm" and quote is None:
        return token_page(request,lang,t[action+"_title"],format_html("<p>{}</p>",t["unavailable"]),409)
    if request.method=="GET":
        # No confirmation or unsubscribe due to automatic email-link scanners.
        form=format_html('<p>{}</p><form action="{}" method="post"><input type="hidden" name="csrfmiddlewaretoken" value="{}">'
                         '<input type="hidden" name="lang" value="{}"><input type="hidden" name="token" value="{}"><button class="btn" type="submit">{}</button></form>',
                         quote.label if quote else "",reverse("price_alert_"+action),get_token(request),lang,token,t[action+"_cta"])
        return token_page(request,lang,t[action+"_title"],form)
    if action=="confirm":
        query.filter(confirmed_at__isnull=True).update(confirmed_at=timezone.now(),last_observed_on=quote.day,last_value=quote.value,last_currency=quote.currency)
        result=t["confirmed"]
    else:
        query.delete()
        result=t["unsubscribed"]
    return token_page(request,lang,result,"")

def _deliver(member,event,quote):
    t=COPY[member.language]; old=f"{event.previous_value:.4f}".rstrip("0").rstrip(".")
    new=f"{event.new_value:.4f}".rstrip("0").rstrip(".")
    return _mail(member,t["alert_subject"],"\n\n".join((t["alert_intro"],quote.label,
        f'{t["old"]}: {old} {quote.currency}/kg · {event.previous_on}',
        f'{t["new"]}: {new} {quote.currency}/kg · {event.observed_on}',
        t["source"]+"\n"+settings.SITE_URL+quote.url,t["unsubscribe_cta"]+"\n"+_link(member,"unsubscribe"))))

def dispatch(*, send=False, limit=100):
    """Dry-run by default; only the verified-publication job may pass send=True.
    A claim is persisted before SMTP, preventing repeat sends after interrupts.
    An ambiguous SMTP failure is not automatically retried."""
    if send and not ready(): raise RuntimeError("Dedicated price-alert SMTP unavailable")
    summary={"eligible":0,"unchanged":0,"sent":0,"uncertain":0,"skipped":0}
    caches={}
    ids=PriceAlertSubscription.objects.filter(confirmed_at__isnull=False).order_by("pk").values_list("pk",flat=True)
    for pk in ids.iterator():
        if summary["eligible"]>=limit: break
        with transaction.atomic():
            member=PriceAlertSubscription.objects.select_for_update().filter(pk=pk,confirmed_at__isnull=False).first()
            if member is None: continue
            lang=locale(member.language)
            if lang not in caches: caches[lang]=catalogue(lang)
            quote=caches[lang].get(member.series_key)
            if not quote or member.last_value is None or not member.last_observed_on or member.last_currency!=quote.currency:
                summary["skipped"]+=1
                continue
            if quote.day <= member.last_observed_on:
                # A verified same-day revision is reflected in the baseline but
                # is not treated as a fresh trading day or replayed as an alert.
                if send and quote.day==member.last_observed_on and quote.value!=member.last_value:
                    member.last_value=quote.value; member.save(update_fields=["last_value"])
                summary["unchanged"]+=1; continue
            if quote.value==member.last_value:
                if send:
                    member.last_observed_on=quote.day; member.save(update_fields=["last_observed_on"])
                summary["unchanged"]+=1; continue
            if PriceAlertDispatch.objects.filter(subscription=member,observed_on=quote.day).exists():
                summary["skipped"]+=1; continue
            summary["eligible"]+=1
            if not send: continue
            event=PriceAlertDispatch.objects.create(subscription=member,previous_on=member.last_observed_on,
                previous_value=member.last_value,observed_on=quote.day,new_value=quote.value,currency=quote.currency)
            member.last_observed_on=quote.day; member.last_value=quote.value
            member.save(update_fields=["last_observed_on","last_value"])
        # If unsubscribe occurred while claiming, no longer send.
        if not PriceAlertSubscription.objects.filter(pk=member.pk,confirmed_at__isnull=False).exists():
            summary["skipped"]+=1; continue
        try:
            ok=_deliver(member,event,quote)
        except (SMTPException,OSError,ValueError) as exc:
            log.warning("Price alert SMTP outcome uncertain (%s).",type(exc).__name__)
            ok=False
        PriceAlertDispatch.objects.filter(pk=event.pk).update(status="sent" if ok else "uncertain",finished_at=timezone.now())
        summary["sent" if ok else "uncertain"]+=1
    return summary
