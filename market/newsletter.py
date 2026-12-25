"""Double-opt-in signups for MEVERDI; does not send campaigns or import contacts."""
from datetime import timedelta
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
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods, require_POST

from .models import NewsletterDispatchWindow, NewsletterSubscriber
from .newsletter_copy import COPY

log = logging.getLogger(__name__)
MAX_CONFIRM_AGE = timedelta(days=2)
RESEND_AFTER = timedelta(minutes=15)
GLOBAL_WINDOW = timedelta(minutes=1)
GLOBAL_LIMIT = 12
PENDING_RETENTION = timedelta(days=7)
STATUS = {'check','invalid','unavailable','busy'}


def locale(value):
    return value if value in COPY else 'en'


def newsletter_ready():
    return bool(settings.NEWSLETTER_SMTP_READY)


def form_markup(request, lang, location, *, anchor='newsletter', top=False):
    t = COPY[lang]
    status = request.GET.get('newsletter', '')
    if status not in STATUS:
        status = ''
    ready = newsletter_ready()
    disabled = '' if ready else 'disabled'
    feedback = status or ('' if ready else 'unavailable')
    placement = 'newsletter-home-top' if top else ('newsletter-home' if location == 'home' else 'newsletter-prices')
    if anchor != 'newsletter':
        feedback = '' if ready else 'unavailable'
    note = format_html('<p class="newsletter-status" role="status">{}</p>', t[feedback]) if feedback else ''
    return format_html(
        '<section class="newsletter-signup {}" id="{}" aria-labelledby="{}-heading">'
        '<h2 id="{}-heading">{}</h2><p>{}</p>{}'
        '<form action="{}" method="post">'
        '<input type="hidden" name="csrfmiddlewaretoken" value="{}">'
        '<input type="hidden" name="lang" value="{}"><input type="hidden" name="location" value="{}">'
        '<div class="newsletter-fields"><label for="{}-email">{}</label>'
        '<div class="newsletter-line"><input id="{}-email" type="email" inputmode="email" '
        'name="email" autocomplete="email" dir="ltr" required maxlength="254" {}>'
        '<button type="submit" {}>{}</button></div></div>'
        '<label class="newsletter-consent"><input type="checkbox" name="consent" value="1" required {}>{}</label>'
        '<div hidden aria-hidden="true"><input name="organization" tabindex="-1" autocomplete="off"></div>'
        '</form></section>',
        placement, anchor, anchor, anchor, t['title'], t['intro'], note, reverse('newsletter_subscribe'), get_token(request),
        lang, location, anchor, t['email'], anchor, disabled, disabled, t['join'], disabled, t['consent'],
    )


def signup_redirect(lang, location, status):
    path = '/prices/' if location == 'prices' else '/'
    lang_prefix = '' if lang == 'en' else '/' + lang
    response = HttpResponse(status=303)
    response['Location'] = f'{lang_prefix}{path}?newsletter={status}#newsletter'
    return response


def send_confirmation(subscriber):
    t = COPY[subscriber.language]
    claim = {'id': subscriber.pk, 'ref': str(subscriber.reference), 'lang': subscriber.language}
    def link(action):
        token = signing.dumps(claim, salt=f'meverdi.newsletter.{action}.v1')
        return settings.SITE_URL + reverse(f'newsletter_{action}') + '?' + urlencode({'lang': subscriber.language, 'token': token})
    body = '\n\n'.join((t['mail_intro'], link('confirm'), t['mail_ignore'], t['mail_unsubscribe'] + '\n' + link('unsubscribe')))
    with get_connection(
        backend=settings.NEWSLETTER_EMAIL_BACKEND,
        host=settings.NEWSLETTER_SMTP_HOST, port=settings.NEWSLETTER_SMTP_PORT,
        username=settings.NEWSLETTER_SMTP_USER, password=settings.NEWSLETTER_SMTP_PASSWORD,
        use_tls=not settings.NEWSLETTER_SMTP_SSL, use_ssl=settings.NEWSLETTER_SMTP_SSL, timeout=8,
    ) as connection:
        return EmailMessage(
            subject=t['mail_subject'], body=body, from_email=settings.NEWSLETTER_FROM,
            to=[subscriber.email], reply_to=['info@meverdi.com'], connection=connection,
        ).send(fail_silently=False) == 1


@require_POST
@csrf_protect
@never_cache
def subscribe(request):
    lang = locale(request.POST.get('lang'))
    location = 'prices' if request.POST.get('location') == 'prices' else 'home'
    if not newsletter_ready():
        return signup_redirect(lang, location, 'unavailable')
    if request.POST.get('organization'):
        return signup_redirect(lang, location, 'check')
    email = request.POST.get('email', '').strip().lower()
    try:
        validate_email(email)
        if len(email) > 254 or request.POST.get('consent') != '1':
            raise ValidationError('Invalid signup form')
    except ValidationError:
        return signup_redirect(lang, location, 'invalid')

    now = timezone.now()
    with transaction.atomic():
        existing = NewsletterSubscriber.objects.filter(email=email).first()
        if existing and (existing.confirmed_at or (existing.last_sent_at and existing.last_sent_at > now - RESEND_AFTER)):
            return signup_redirect(lang, location, 'check')
        NewsletterDispatchWindow.objects.get_or_create(pk=1, defaults={'started_at': now})
        rotated = NewsletterDispatchWindow.objects.filter(pk=1, started_at__lte=now-GLOBAL_WINDOW).update(started_at=now, sent=0)
        if rotated:
            NewsletterSubscriber.objects.filter(confirmed_at__isnull=True, requested_at__lt=now-PENDING_RETENTION).delete()
        within_limit = NewsletterDispatchWindow.objects.filter(pk=1, sent__lt=GLOBAL_LIMIT).update(sent=F('sent')+1)
        if not within_limit:
            return signup_redirect(lang, location, 'busy')
        subscriber, _ = NewsletterSubscriber.objects.get_or_create(
            email=email, defaults={'language': lang, 'requested_at': now},
        )
        claimed = NewsletterSubscriber.objects.filter(pk=subscriber.pk, confirmed_at__isnull=True).filter(
            Q(last_sent_at__isnull=True) | Q(last_sent_at__lte=now-RESEND_AFTER),
        ).update(last_sent_at=now, requested_at=now, language=lang)
    if not claimed:
        return signup_redirect(lang, location, 'check')
    subscriber.language = lang
    try:
        if send_confirmation(subscriber):
            return signup_redirect(lang, location, 'check')
    except (SMTPException, OSError, ValueError) as exc:
        log.warning('Newsletter confirmation could not be handed to the SMTP service (%s).', type(exc).__name__)
    NewsletterSubscriber.objects.filter(pk=subscriber.pk, last_sent_at=now, confirmed_at__isnull=True).update(last_sent_at=None)
    return signup_redirect(lang, location, 'unavailable')


def token_page(request, lang, title, body, code=200):
    dir_attr = 'rtl' if lang in ('ar', 'fa') else 'ltr'
    tag = 'zh-Hans' if lang == 'zh' else lang
    home = '/' if lang == 'en' else f'/{lang}/'
    content = format_html(
        '<!doctype html><html lang="{}" dir="{}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow"><title>{} | MEVERDI</title>'
        '<link rel="stylesheet" href="/assets/press.css?v=newsletter"></head>'
        '<body><main class="wrap newsletter-token"><p>MEVERDI</p><h1>{}</h1>{}<p><a href="{}">{}</a></p></main></body></html>',
        tag, dir_attr, title, title, body, home, COPY[lang]['back'],
    )
    response = HttpResponse(content, status=code)
    response['Referrer-Policy'] = 'no-referrer'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response


@require_http_methods(['GET','POST'])
@csrf_protect
@never_cache
def confirm(request):
    return handle_token(request, 'confirm')


@require_http_methods(['GET','POST'])
@csrf_protect
@never_cache
def unsubscribe(request):
    return handle_token(request, 'unsubscribe')


def handle_token(request, action):
    supplied = request.POST if request.method == 'POST' else request.GET
    lang = locale(supplied.get('lang'))
    t = COPY[lang]
    token = supplied.get('token', '')
    title = t[f'{action}_title']
    try:
        if not token or len(token) > 500:
            raise signing.BadSignature()
        claim = signing.loads(token, salt=f'meverdi.newsletter.{action}.v1',
                              max_age=MAX_CONFIRM_AGE if action == 'confirm' else None)
        lang = locale(claim['lang'])
        t = COPY[lang]
        title = t[f'{action}_title']
        query = NewsletterSubscriber.objects.filter(pk=claim['id'], reference=claim['ref'])
        if not query.exists():
            raise signing.BadSignature()
    except (signing.BadSignature, KeyError, TypeError, ValueError, ValidationError):
        return token_page(request, lang, title, format_html('<p>{}</p>', t['invalid_link']), 400)

    if request.method == 'GET':
        # Link scanners only GET; the user must explicitly approve the operation.
        form = format_html(
            '<form action="{}" method="post"><input type="hidden" name="csrfmiddlewaretoken" value="{}">'
            '<input type="hidden" name="lang" value="{}"><input type="hidden" name="token" value="{}">'
            '<button class="btn" type="submit">{}</button></form>',
            reverse(f'newsletter_{action}'), get_token(request), lang, token, t[f'{action}_cta'],
        )
        return token_page(request, lang, title, form)
    if action == 'confirm':
        query.filter(confirmed_at__isnull=True).update(confirmed_at=timezone.now())
        result = t['confirmed']
    else:
        query.delete()
        result = t['unsubscribed']
    return token_page(request, lang, result, '')
