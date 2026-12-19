import re
from html import unescape
from django.test import TestCase, override_settings
from edition.localized import localized_url
from edition.editorial_series import LANGUAGES, SERIES_SLUGS, SERIES_TEXT, SERIES_PICTURES, SERIES_REFS
from edition.editorial_series_art import COVER_ART

@override_settings(PUBLIC_INDEXING=True)
class EditorialSeriesTests(TestCase):
    def test_ten_original_covers_with_all_locale_editions(self):
        self.assertEqual(len(SERIES_SLUGS), 10)
        self.assertEqual(len(set(SERIES_SLUGS)), 10)
        self.assertEqual(len(set(SERIES_PICTURES.values())), 10)
        self.assertEqual(len(set(COVER_ART.values())), 10)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for lang in LANGUAGES:
            archive = self.client.get(localized_url(lang, '/articles/')).content.decode()
            for slug in SERIES_SLUGS:
                article = localized_url(lang, f'/articles/{slug}/')
                self.assertIn(f'href="{article}"', archive)
                self.assertIn(f'{article}</loc>', sitemap)
                with self.subTest(lang=lang, slug=slug):
                    response = self.client.get(article)
                    self.assertEqual(response.status_code, 200)
                    html = response.content.decode()
                    self.assertIn(f'buyer-illustration {SERIES_PICTURES[slug]}', html)
                    self.assertIn(SERIES_TEXT[lang][slug]['title'], unescape(html))
                    self.assertGreaterEqual(len(re.findall(r'hreflang=', html)), len(LANGUAGES))
                    self.assertTrue(any(url in unescape(html) for key, (_, _, _, url) in SERIES_REFS.items()
                                        if key.startswith(f'series-{slug}-')))
