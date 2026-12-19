import json
import re

from django.test import TestCase, override_settings
from django.urls import reverse

from edition.about import COPY


@override_settings(SITE_URL='https://meverdi.com', PUBLIC_INDEXING=True)
class AboutAndBrandTests(TestCase):
    def structured_data(self, response):
        return [json.loads(value) for value in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>',
            response.content.decode(), re.S)]

    def test_website_brand_schema_is_on_canonical_domain_home(self):
        home = self.client.get('/', secure=True)
        site, = [item for item in self.structured_data(home) if item['@type'] == 'WebSite']
        self.assertEqual((site['name'], site['alternateName'], site['url']),
                         ('MEVERDI', 'meverdi.com', 'https://meverdi.com/'))
        self.assertContains(home, '<meta property="og:site_name" content="MEVERDI">')
        for path in ('/fa/', '/about/', '/prices/'):
            self.assertFalse(any(item['@type'] == 'WebSite'
                                 for item in self.structured_data(self.client.get(path, secure=True))))

    def test_about_has_footer_navigation_and_own_canonical_in_eight_languages(self):
        sitemap = self.client.get('/sitemap.xml', secure=True).content.decode()
        self.assertEqual(reverse('about'), '/about/')
        for lang, (label, heading, *_) in COPY.items():
            with self.subTest(lang=lang):
                prefix = '' if lang == 'en' else '/' + lang
                route = prefix + '/about/'
                home = self.client.get(prefix + '/', secure=True)
                self.assertContains(home, f'<a href="{route}">{label}</a>', html=True)
                about = self.client.get(route, secure=True)
                self.assertContains(about, f'<h1>{heading}</h1>', html=True)
                self.assertNotContains(about, 'aranikco.com')
                self.assertNotContains(about, 'data-promo="aranik"')
                self.assertNotContains(about, 'name="robots"')
                self.assertContains(about, f'<link rel="canonical" href="https://meverdi.com{route}">', html=True)
                self.assertContains(about, 'hreflang="x-default" href="https://meverdi.com/about/"')
                self.assertEqual(about.content.decode().count('rel="alternate" hreflang'), 9)
                self.assertIn(f'{route}</loc>', sitemap)
                self.assertEqual(self.structured_data(about)[0]['@type'], 'AboutPage')
                if lang in ('fa', 'ar'):
                    self.assertContains(about, 'dir="rtl"')
