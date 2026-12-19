from django.test import TestCase
from edition.localized import LOCALES, localized_url


class MarketWatchTests(TestCase):
    def test_market_watch_keeps_four_markets_and_cites_observations(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                res=self.client.get(localized_url(lang,'/'))
                part=res.content.decode().split('class="market-cards"',1)[1].split('</section>',1)[0]
                for code in ('ir','tr','us','it'):
                    self.assertEqual(part.count(f'data-market="{code}"'), 1)
                for code in ('es','gr'):
                    self.assertNotIn(f'data-market="{code}"',part)
                for datum in ('$12.68','$15.00','$143.75 / 25 lb','€14.00/kg','2026-12-18','2026-12-17'):
                    self.assertIn(datum, part)
                self.assertIn('ams_2293_01701.pdf',part)
                self.assertIn('ismeamercati.it/ortofrutta/frutta-in-guscio',part)
