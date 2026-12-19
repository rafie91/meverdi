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
