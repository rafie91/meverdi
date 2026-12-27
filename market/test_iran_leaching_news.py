from django.test import TestCase
from edition.localized import localized_url, LOCALES
from edition.editorial_photos import EDITORIAL_PHOTOS
from edition.build import stories

class IranLeachingNewsTests(TestCase):
    def test_source_dated_brief_with_original_localized_photo(self):
        slug = 'iran-winter-orchard-leaching-report-2026'
        page = '/news/' + slug + '/'
        story = stories[slug]
        photo = EDITORIAL_PHOTOS[story['photo']]
        self.assertEqual(story['date'], '2026-12-20')
        self.assertEqual(story['publication_date'], '2026-12-26')
        self.assertEqual(photo['license'], 'CC BY-SA 4.0')
        self.assertEqual(len([s for s in stories.values() if s['photo'] == story['photo']]), 1)
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                route=localized_url(lang,page)
                body=self.client.get(route)
                self.assertEqual(body.status_code, 200)
                for key in ('news-iran-kerman-leaching.webp', 'LBM1948', 'CC BY-SA 4.0', 'Pistachio_Iran_IPA/1489', '2026-12-20'):
                    self.assertContains(body,key)
                self.assertContains(body,photo['labels'][lang])
                self.assertContains(self.client.get(localized_url(lang,'/news/')),route)
                # Homepage news is a rolling selection; older reports remain in the archive.
