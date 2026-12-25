import re
from datetime import timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.core import mail, signing
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from edition.localized import localized_url
from .models import NewsletterDispatchWindow, NewsletterSubscriber
from .newsletter import GLOBAL_LIMIT
from .newsletter_copy import COPY


@override_settings(
    NEWSLETTER_EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    NEWSLETTER_SMTP_READY=True, NEWSLETTER_FROM='market@news.example.com',
)
class NewsletterTests(TestCase):
    def signup(self, address='Person@example.com', **extras):
        fields = {'email': address, 'consent': '1', 'location': 'prices', 'lang': 'fa'}
        return self.client.post('/newsletter/subscribe/', {**fields, **extras}, secure=True)

    def mail_links(self):
        urls = [urlsplit(line) for line in mail.outbox[-1].body.splitlines() if line.startswith('https://')]
        return [u.path + '?' + u.query for u in urls]

    def finish(self, url):
        u = urlsplit(url)
        return self.client.post(u.path, {k: v[0] for k, v in parse_qs(u.query).items()}, secure=True)

    def test_form_is_in_home_footer_and_below_price_tables_in_every_language(self):
        for lang, strings in COPY.items():
            with self.subTest(lang=lang):
                home = self.client.get(localized_url(lang, '/'), secure=True).content.decode()
                prices = self.client.get(localized_url(lang, '/prices/'), secure=True).content.decode()
                self.assertIn(strings['title'], home)
                self.assertLess(home.index('<footer>'), home.index('class="newsletter-signup newsletter-home"'))
                self.assertLess(prices.index('id="cn"'), prices.index('class="newsletter-signup newsletter-prices"'))
                self.assertLess(prices.index('id="newsletter"'), prices.index('<footer>'))
                self.assertLess(home.index('class="newsletter-signup newsletter-home-top"'), home.index('class="home-board"'))
                for body, count in ((home, 2), (prices, 1)):
                    self.assertEqual(body.count('action="/newsletter/subscribe/"'), count)
                    self.assertEqual(body.count('name="csrfmiddlewaretoken"'), count)
                self.assertEqual(home.count('id="newsletter-email"'), 1)
                self.assertEqual(home.count('id="newsletter-footer-email"'), 1)
                self.assertNotContains(self.client.get(localized_url(lang, '/articles/'), secure=True), 'action="/newsletter/subscribe/"')

    def test_confirmation_then_unsubscribe_requires_explicit_post(self):
        r = self.signup()
        self.assertEqual(r.status_code, 303)
        self.assertEqual(r['Location'], '/fa/prices/?newsletter=check#newsletter')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['person@example.com'])
        member = NewsletterSubscriber.objects.get()
        self.assertIsNone(member.confirmed_at)
        confirm_url, unsubscribe_url = self.mail_links()
        self.assertEqual(self.client.get(confirm_url, secure=True).status_code, 200)
        member.refresh_from_db()
        self.assertIsNone(member.confirmed_at)
        self.assertContains(self.finish(confirm_url), COPY['fa']['confirmed'])
        member.refresh_from_db()
        self.assertIsNotNone(member.confirmed_at)
        self.assertEqual(self.signup('PERSON@example.com').status_code, 303)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.client.get(unsubscribe_url, secure=True).status_code, 200)
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)
        self.assertContains(self.finish(unsubscribe_url), COPY['fa']['unsubscribed'])
        self.assertEqual(NewsletterSubscriber.objects.count(), 0)

    def test_invalid_expired_duplicate_and_consent(self):
        self.assertIn('newsletter=invalid', self.signup('invalid')['Location'])
        self.assertIn('newsletter=invalid', self.signup(consent='')['Location'])
        self.assertIn('newsletter=check', self.signup(organization='automated')['Location'])
        self.assertEqual(NewsletterSubscriber.objects.count(), 0)
        self.signup()
        self.signup('person@Example.COM')
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        confirm_url, _ = self.mail_links()
        self.assertEqual(self.client.get('/newsletter/confirm/?lang=fa&token=invalid', secure=True).status_code, 400)
        with patch('django.core.signing.time.time', return_value=timezone.now().timestamp()+timedelta(hours=49).total_seconds()):
            self.assertEqual(self.client.get(confirm_url, secure=True).status_code, 400)
        self.assertIsNone(NewsletterSubscriber.objects.get().confirmed_at)
        token = signing.dumps({'id': 1}, salt='meverdi.newsletter.confirm.v1')
        self.assertEqual(self.client.get('/newsletter/confirm/', {'token': token}, secure=True).status_code, 400)

    def test_csrf_and_global_limit(self):
        client = Client(enforce_csrf_checks=True)
        path = '/newsletter/subscribe/'
        response = client.get('/prices/', secure=True)
        token = re.search(r'name="csrfmiddlewaretoken" value="(\w+)"', response.content.decode())[1]
        self.assertEqual(client.post(path, {'email':'person@example.com','consent':'1'}, secure=True).status_code, 403)
        self.assertEqual(client.post(path, {'email':'person@example.com','consent':'1','csrfmiddlewaretoken':token},
                                     secure=True, HTTP_REFERER='https://testserver/prices/').status_code, 303)
        NewsletterDispatchWindow.objects.update(sent=GLOBAL_LIMIT)
        self.assertIn('newsletter=busy',self.signup('other@example.com')['Location'])
        self.assertEqual(len(mail.outbox),1)

    @override_settings(NEWSLETTER_SMTP_READY=False)
    def test_unconfigured_delivery_does_not_collect_email(self):
        self.assertContains(self.client.get('/prices/', secure=True), COPY['en']['unavailable'])
        self.assertIn('newsletter=unavailable', self.signup()['Location'])
        self.assertFalse(NewsletterSubscriber.objects.exists())

    @patch('market.newsletter.send_confirmation', return_value=False)
    def test_provider_error_reports_unavailable(self, mock_send):
        self.assertIn('newsletter=unavailable', self.signup()['Location'])
        member = NewsletterSubscriber.objects.get()
        self.assertIsNone(member.confirmed_at)
        self.assertIsNone(member.last_sent_at)
