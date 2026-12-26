from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.core import mail
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from django.urls import reverse

from edition.localized import localized_url, LABELS
from edition.turkey_dashboard import observations, grouped, series_key
from edition.turkey_dashboard_copy import COPY as D
from .price_alerts import catalogue, Quote, dispatch, quote_key
from .price_alert_copy import COPY as A
from .models import NewsletterSubscriber, PriceAlertSubscription, PriceAlertDispatch


@override_settings(PUBLIC_INDEXING=True, SITE_URL="https://meverdi.com", NEWSLETTER_EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", NEWSLETTER_SMTP_READY=True, NEWSLETTER_FROM="market@example.test")
class TurkeyPriceTests(TestCase):
    def test_comparison_history_and_weekly_report_available_in_all_locales(self):
        slug="/news/turkey-pistachio-market-week-52-2026/"
        sitemap=self.client.get("/sitemap.xml",secure=True).content.decode()
        for lang in LABELS:
            with self.subTest(lang=lang):
                for page in ("/prices/","/prices/nizip/",slug):
                    url=localized_url(lang,page)
                    r=self.client.get(url,secure=True)
                    self.assertEqual(r.status_code,200)
                    self.assertContains(r, 'rel="canonical" href="https://meverdi.com'+url+'"')
                    self.assertIn(url+"</loc>",sitemap)
                hub=self.client.get(localized_url(lang,"/prices/"),secure=True)
                landing=self.client.get(localized_url(lang,"/prices/nizip/"),secure=True)
                self.assertContains(hub,D[lang]["title"])
                self.assertContains(landing,D[lang]["title"])
                self.assertContains(landing,D[lang]["history"])
                self.assertContains(landing,D[lang]["no_quote"])
                for word in ("Nizip","Gaziantep","Şanlıurfa","Siirt","2026-12-25"):
                    self.assertContains(landing,word)
                self.assertContains(landing,localized_url(lang,slug))
                self.assertContains(hub,localized_url(lang,"/prices/nizip/")+"#turkey-exchange")
                self.assertContains(landing,localized_url(lang,"/articles/reading-shell-trade/"))
                self.assertContains(hub,A[lang]["consent"])
                self.assertContains(landing,'action="/price-alert/subscribe/"')
                self.assertContains(hub,'action="/newsletter/subscribe/"')
                self.assertContains(landing,'id="price-alert-series"')
                self.assertContains(landing,"borsa.tobb.org.tr")
                self.assertContains(landing,"uye.sutb.org.tr")
        self.assertContains(self.client.get("/tr/prices/nizip/",secure=True),"<title>Nizip Ticaret Borsası Antep Fıstığı Fiyatları – Güncel Kg Fiyatı | MEVERDI</title>")

    def test_derived_nizip_is_not_siirt_market_and_dated_nizip_revisions_match(self):
        rows=observations()
        self.assertEqual(len({(*series_key(r),r["day"]) for r in rows}),len(rows))
        self.assertFalse(any(r["market"]=="siirt" for r in rows))
        self.assertTrue(any(r["market"]=="nizip" and "SİİRT" in r["product"] for r in rows))
        key=("nizip","antep boz kavlak fistik","hms")
        history={r["day"]:Decimal(str(r["mean"])) for r in grouped()[key]}
        self.assertEqual(history["2026-12-23"],Decimal("681.26"))
        self.assertEqual(history["2026-12-25"],Decimal("674.15"))
        self.assertGreaterEqual(len(history),5)
        for k,values in grouped().items():
            self.assertEqual(sorted(r["day"] for r in values),[r["day"] for r in values])
        self.assertGreater(len(catalogue("tr")),20)


@override_settings(SITE_URL="https://meverdi.com", NEWSLETTER_EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", NEWSLETTER_SMTP_READY=True, NEWSLETTER_FROM="market@example.test")
class PriceAlertTests(TestCase):
    def setUp(self):
        self.key=quote_key("nizip","boz","hms","TRY")
        self.day=timezone.localdate()-timedelta(days=2)
        self.old=Quote(self.key,"Nizip · Boz · HMS",self.day,Decimal("100"),"TRY","/prices/nizip/")
    def signup(self, **kw):
        fields={"email":"reader@example.test","series":self.key,"consent":"1","lang":"tr","location":"nizip"}
        return self.client.post(reverse("price_alert_subscribe"),{**fields,**kw},secure=True)
    def link(self,name):
        return next(line for line in mail.outbox[-1].body.splitlines() if line.startswith("https://") and name in line)
    def finish(self,url):
        u=urlsplit(url)
        return self.client.post(u.path,{k:v[0] for k,v in parse_qs(u.query).items()},secure=True)
    def test_optin_baseline_scanner_safety_and_exact_once_alert(self):
        NewsletterSubscriber.objects.create(email="legacy@example.test",language="tr",confirmed_at=timezone.now())
        with patch("market.price_alerts.catalogue",return_value={self.key:self.old}):
            self.assertIn("price_alert=invalid",self.signup(consent="")["Location"])
            self.assertIn("price_alert=invalid",self.signup(series="bad")["Location"])
            self.assertEqual(self.signup()["Location"],"/tr/prices/nizip/?price_alert=check#price-alerts")
            self.signup(email="READER@example.test")
            self.assertEqual(len(mail.outbox),1)
            sub=PriceAlertSubscription.objects.get()
            self.assertIsNone(sub.confirmed_at)
            confirm=self.link("/confirm/")
            unsub=self.link("/unsubscribe/")
            self.assertEqual(self.client.get(confirm,secure=True).status_code,200)
            sub.refresh_from_db();self.assertIsNone(sub.confirmed_at)
            self.assertContains(self.finish(confirm),A["tr"]["confirmed"])
            sub.refresh_from_db();self.assertEqual(sub.last_value,Decimal("100"))
        revised=Quote(self.key,self.old.label,self.day,Decimal("101"),"TRY",self.old.url)
        with patch("market.price_alerts.catalogue",return_value={self.key:revised}):
            self.assertEqual(dispatch(send=True)["sent"],0)
            sub.refresh_from_db();self.assertEqual(sub.last_value,Decimal("101"))
        changed=Quote(self.key,self.old.label,self.day+timedelta(days=1),Decimal("102"),"TRY",self.old.url)
        with patch("market.price_alerts.catalogue",return_value={self.key:changed}):
            self.assertEqual(dispatch()["eligible"],1)
            self.assertFalse(PriceAlertDispatch.objects.exists())
            self.assertEqual(dispatch(send=True)["sent"],1)
            self.assertEqual(dispatch(send=True)["sent"],0)
            self.assertEqual(PriceAlertDispatch.objects.count(),1)
            self.assertEqual(len(mail.outbox),2)
            self.assertEqual(mail.outbox[-1].to,["reader@example.test"])
            self.assertIn("102 TRY/kg",mail.outbox[-1].body)
            self.assertIn("/price-alert/unsubscribe/",mail.outbox[-1].body)
        self.assertEqual(self.client.get(unsub,secure=True).status_code,200)
        self.assertEqual(PriceAlertSubscription.objects.count(),1)
        self.assertContains(self.finish(unsub),A["tr"]["unsubscribed"])
        self.assertFalse(PriceAlertSubscription.objects.exists())
        self.assertEqual(NewsletterSubscriber.objects.count(),1)

    def test_no_send_for_same_quote_missing_series_or_noncomparable_currency(self):
        member=PriceAlertSubscription.objects.create(email="reader@example.test",series_key=self.key,language="en",
            confirmed_at=timezone.now(),last_observed_on=self.day,last_value=Decimal("100"),last_currency="TRY")
        same=Quote(self.key,self.old.label,self.day+timedelta(days=1),Decimal("100"),"TRY",self.old.url)
        with patch("market.price_alerts.catalogue",return_value={self.key:same}):
            self.assertEqual(dispatch(send=True)["sent"],0)
            member.refresh_from_db();self.assertEqual(member.last_observed_on,same.day)
        mismatch=Quote(self.key,self.old.label,self.day+timedelta(days=2),Decimal("101"),"USD",self.old.url)
        with patch("market.price_alerts.catalogue",return_value={self.key:mismatch}):
            self.assertEqual(dispatch(send=True)["sent"],0)
        with patch("market.price_alerts.catalogue",return_value={}):
            self.assertEqual(dispatch(send=True)["sent"],0)
        self.assertFalse(PriceAlertDispatch.objects.exists())

    def test_csrf_required_and_smtp_unavailable_does_not_collect(self):
        client=Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("price_alert_subscribe"),{"email":"reader@example.test","consent":"1","series":self.key},secure=True).status_code,403)
        with self.settings(NEWSLETTER_SMTP_READY=False):
            self.assertIn("price_alert=unavailable",self.signup()["Location"])
        self.assertFalse(PriceAlertSubscription.objects.exists())
