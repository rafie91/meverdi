import re
from html import unescape
from django.test import TestCase, override_settings
from edition.localized import localized_url
from edition.editorial_series import LANGUAGES, SERIES_SLUGS, SERIES_TEXT, SERIES_PICTURES, SERIES_REFS
from edition.editorial_photos import EDITORIAL_PHOTOS

@override_settings(PUBLIC_INDEXING=True)
class EditorialSeriesTests(TestCase):
    def test_unique_real_photographs_with_all_locale_editions(self):
        self.assertEqual(len(SERIES_SLUGS), 12)
        self.assertEqual(len(set(SERIES_SLUGS)), 12)
        self.assertEqual(len(set(SERIES_PICTURES.values())), 12)
        self.assertEqual(len({EDITORIAL_PHOTOS[key]['file'] for key in SERIES_PICTURES.values()}), 12)
        self.assertEqual(len({EDITORIAL_PHOTOS[key]['page'] for key in SERIES_PICTURES.values()}), 12)
        for photo in EDITORIAL_PHOTOS.values():
            response = self.client.get('/assets/' + photo['file'])
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response['Content-Type'].startswith('image/'))
            response.close()
        self.assertIn('eu-bulk-pistachio-import-requirements', SERIES_SLUGS)
        self.assertIn('compare-pistachio-export-grades', SERIES_SLUGS)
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
                    key = SERIES_PICTURES[slug]
                    photo = EDITORIAL_PHOTOS[key]
                    self.assertIn(f'editorial-photo {key}', html)
                    self.assertIn(f'src="/assets/{photo["file"]}"', html)
                    self.assertIn(photo['labels'][lang], unescape(html))
                    self.assertIn(photo['page'], unescape(html))
                    self.assertIn(photo['license_url'], unescape(html))
                    self.assertNotIn('buyer-illustration '+key, html)
                    self.assertIn(SERIES_TEXT[lang][slug]['title'], unescape(html))
                    self.assertGreaterEqual(len(re.findall(r'hreflang=', html)), len(LANGUAGES))
                    self.assertTrue(any(url in unescape(html) for key, (_, _, _, url) in SERIES_REFS.items()
                                        if key.startswith(f'series-{slug}-')))

    def test_shell_and_kernel_guide_uses_real_cover(self):
        photo = EDITORIAL_PHOTOS['yield-guide']
        for lang in ('en', 'fa', 'de', 'tr'):
            with self.subTest(lang=lang):
                url = localized_url(lang, '/articles/shell-vs-kernel-buying-price/')
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                body = unescape(response.content.decode())
                self.assertIn(f'src="/assets/{photo["file"]}"', body)
                self.assertIn(photo['labels'][lang], body)
                self.assertIn(photo['page'], body)
                self.assertNotIn('buyer-illustration yield-guide', body)

    def test_stale_pistachio_guide_uses_real_cover(self):
        photo = EDITORIAL_PHOTOS['receipt-guide']
        for lang in ('en', 'fa', 'de', 'tr'):
            with self.subTest(lang=lang):
                url = localized_url(lang, '/articles/stale-pistachios-goods-receipt/')
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                body = unescape(response.content.decode())
                self.assertIn(f'src="/assets/{photo["file"]}"', body)
                self.assertIn(photo['labels'][lang], body)
                self.assertIn(photo['page'], body)
                self.assertNotIn('buyer-illustration receipt-guide', body)
