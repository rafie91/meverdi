from datetime import datetime, timedelta, timezone as utc
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from edition.localized import LOCALES, localized_url
from market.models import Article


class HomeDesignTests(TestCase):
    def test_quick_access_and_market_board_in_all_editions(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                response = self.client.get(localized_url(lang, '/'))
                self.assertContains(response, 'class="home-board"', count=1)
                self.assertContains(response, 'class="home-quick"', count=1)
                self.assertContains(response, 'class="market-cards"', count=1)
                self.assertContains(response, 'class="home-agenda"', count=1)
                self.assertContains(response, 'id="inline-ad-home"', count=1)
                for section in ('/prices/', '/news/', '/events/'):
                    self.assertContains(response, 'href="'+localized_url(lang, section)+'"')
                if lang != 'en':
                    self.assertNotContains(response, '>Exhibition calendar<')
                    self.assertContains(response, 'dir="rtl"' if lang in ('ar', 'fa') else 'dir="ltr"')

    @patch('django.utils.timezone.now', return_value=datetime(2030, 1, 1, tzinfo=utc.utc))
    def test_published_news_and_not_drafts_in_latest_rail(self, ignored):
        for label, published in [('New test report', timezone.now()-timedelta(days=1)),
                                 ('Hidden draft report', None)]:
            Article.objects.create(slug=label.lower().replace(' ','-'), title=label,
                                   summary='Summary', body='Body', category='news',
                                   published_at=published, source_url='https://example.org/')
        document=self.client.get('/').content.decode()
        first_news=document.split('id="latest"',1)[1].split('</section>',1)[0]
        self.assertIn('New test report',first_news)
        self.assertNotIn('Hidden draft report',document)

    def test_world_news_dynamically_selects_recent_distinct_countries(self):
        from edition.build import world_news
        rows = [
            {'slug': 'old', 'date': '2026-07-01', 'region': 'Spain'},
            {'slug': 'latest', 'date': '2026-12-20', 'publication_date': '2026-12-26', 'region': 'Iran'},
            {'slug': 'duplicate', 'date': '2026-12-24', 'region': 'Iran'},
            {'slug': 'turkey', 'date': '2026-12-25', 'region': 'Türkiye'},
            {'slug': 'italy', 'date': '2026-12-23', 'region': 'Italy'},
            {'slug': 'global', 'date': '2026-12-27', 'region': 'Global'},
        ]
        self.assertEqual([x['slug'] for x in world_news(rows)], ['latest', 'turkey', 'italy'])
        expected = world_news()
        self.assertEqual(len(expected), 3)
        self.assertEqual(len({x['region'] for x in expected}), 3)
        for lang in ('en', *LOCALES):
            document = self.client.get(localized_url(lang, '/')).content.decode()
            section = document.split('id="world-news"', 1)[1].split('</section>', 1)[0]
            for row in expected:
                self.assertIn(localized_url(lang, '/news/' + row['slug'] + '/'), section)
            self.assertNotIn('/news/gafsa-outlook/', section)
