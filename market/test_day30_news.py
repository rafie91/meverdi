from html import escape, unescape
from django.test import TestCase
from edition.localized import localized_url, LOCALES
from edition.editorial_photos import EDITORIAL_PHOTOS
from edition.build import stories, world_news
from edition.daily_news_20261230 import DAILY_META, DAILY_TEXT, DAILY_REFS

class Day30NewsTests(TestCase):
    def test_localized_source_date_archive_and_cover(self):
        for slug, day, country, topic, photo_key, refs, date_kind in DAILY_META:
            story = stories[slug]
            photo = EDITORIAL_PHOTOS[photo_key]
            self.assertEqual(story['publication_date'], '2026-12-30')
            self.assertEqual(story['date'], day)
            self.assertEqual(story['region'], country)
            self.assertEqual(story['date_kind'], date_kind)
            self.assertEqual(len([s for s in stories.values() if s['photo'] == photo_key]), 1)
            for lang in ('en', *LOCALES):
                with self.subTest(slug=slug, lang=lang):
                    route = localized_url(lang, '/news/' + slug + '/')
                    body = self.client.get(route)
                    self.assertContains(body, photo['file'])
                    self.assertIn(photo['labels'][lang], unescape(body.content.decode('utf-8')))
                    self.assertIn(DAILY_TEXT[lang][slug]['title'], unescape(body.content.decode('utf-8')))
                    self.assertIn(photo['artist'], unescape(body.content.decode('utf-8')))
                    self.assertContains(body, day)
                    self.assertContains(body, 'property="og:image"')
                    for ref in refs.split():
                        self.assertContains(body, DAILY_REFS[ref][3])
                    self.assertContains(self.client.get(localized_url(lang, '/news/')), route)

    def test_world_news_has_three_today(self):
        rows = world_news([s for s in stories.values() if s.get('publication_date') == '2026-12-30'])
        if max(s.get('publication_date', s['date']) for s in stories.values() if s['kind']=='news') == '2026-12-30':
            self.assertEqual(world_news(), rows)
            for lang in ('en', *LOCALES):
                home = self.client.get(localized_url(lang, '/'))
                for row in rows:
                    self.assertContains(home, localized_url(lang,'/news/'+row['slug']+'/'))
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({r['region'] for r in rows}), 3)
        self.assertTrue(all(r.get('publication_date')=='2026-12-30' for r in rows))
        for lang in ('en', *LOCALES):
            home = self.client.get(localized_url(lang,'/news/'))
            for row in rows:
                self.assertContains(home,localized_url(lang,'/news/'+row['slug']+'/'))
