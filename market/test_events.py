from urllib.parse import urlsplit
from collections import Counter
from django.test import TestCase, override_settings
from edition.events import EVENTS, COPY, CATEGORIES, REGIONS
from edition.localized import LOCALES, localized_url


@override_settings(PUBLIC_INDEXING=True, SITE_URL='https://meverdi.com', ALLOWED_HOSTS=['testserver', 'meverdi.com'])
class ExhibitionCalendarTests(TestCase):
    def test_calendar_data(self):
        self.assertEqual(len(EVENTS), len({r['name'] for r in EVENTS}))
        self.assertEqual(Counter(r['region'] for r in EVENTS), {'eu': 9, 'asia': 13, 'na': 7, 'me': 7})
        for row in EVENTS:
            self.assertLessEqual(row['start'], row['end'])
            self.assertTrue(row['start'].startswith('2027-'))
            self.assertIn(row['category'], CATEGORIES)
            self.assertIn(row['region'], REGIONS)
            self.assertEqual(urlsplit(row['source']).scheme, 'https')
            self.assertTrue(urlsplit(row['source']).netloc)

    def test_calendar_and_discovery_in_all_languages(self):
        sitemap = self.client.get('/sitemap.xml', HTTP_HOST='meverdi.com')
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                url = localized_url(lang, '/events/')
                resp = self.client.get(url)
                self.assertContains(resp, 'data-event ', count=len(EVENTS))
                self.assertContains(resp, 'data-filterable')
                self.assertContains(resp, 'datetime="2027-01-23"')
                self.assertContains(resp, 'rel="canonical" href="https://meverdi.com'+url+'"')
                self.assertContains(resp, 'hreflang="x-default" href="https://meverdi.com/events/"')
                self.assertContains(sitemap, 'https://meverdi.com'+url+'</loc>')
                if lang != 'en':
                    self.assertContains(resp, COPY[lang]['2027 food trade shows'])
                    self.assertContains(resp, 'dir="rtl"' if lang in ('ar','fa') else 'dir="ltr"')
                for page in ('/', '/news/'):
                    self.assertContains(self.client.get(localized_url(lang, page)), f'href="{url}"')
