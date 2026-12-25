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
                for datum in ('$12.68','$15.00','$143.75 / 25 lb','€14.00/kg','2026-12-23','2026-12-17'):
                    self.assertIn(datum, part)
                self.assertIn('ams_2293_01704.pdf',part)
                self.assertIn('ismeamercati.it/ortofrutta/frutta-in-guscio',part)

    def test_rotation_has_distinct_quotes_and_preserves_localized_links(self):
        import re
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/')).content.decode()
                for code in ('ir', 'tr', 'us', 'it'):
                    deck = re.search(rf'<template data-market-options="{code}">(.*?)</template>', body).group(1)
                    values = re.findall(r'<b><bdi>([^<]+)</bdi>', deck)
                    self.assertGreater(len(values), 1)
                    self.assertEqual(len(set(values)), len(values))
                self.assertIn(localized_url(lang, '/prices/')+'#iran', body)

    def test_price_list_has_all_seven_markets(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                for key in ('iran', 'nizip', 'spain', 'greece', 'us', 'it', 'cn'):
                    self.assertIn(f'<section class="datablock" id="{key}">', body)
                    self.assertIn(f'href="#{key}"', body)
                for rate in ('$20.67', '$17.14', '$32.13'):
                    self.assertIn(rate, body)
                for ref in ('ams_2288_01708.pdf', 'O.17.12.2026.pdf'):
                    self.assertIn(ref, body)

    def test_china_shows_original_range_and_dated_conversion_only_on_prices_page(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                home = self.client.get(localized_url(lang, '/')).content.decode()
                self.assertNotIn('data-market="cn"', home)
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                china = body.split('id="cn">', 1)[1].split('</section>', 1)[0]
                for field in ('2026-12-25', '81–83 CNY/kg', '$12.13–12.43', 'sfgjnm.com', '7.1433 CNY'):
                    self.assertIn(field, china)

    def test_nizip_latest_preserves_distinct_grade_dates(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                section = body.split('id="nizip">',1)[1].split('</section>',1)[0]
                for field in ('2026-12-25','2026-12-24','2026-12-23','2026-12-22','2026-12-21','746.43','650.03','650.00','630.00','1,836.08','2,000.00','1,800.00','$14.46'):
                    self.assertIn(field, section)

    def test_nizip_holiday_uses_previous_fixing_without_redating_quote(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                section = body.split('id="nizip">',1)[1].split('</section>',1)[0]
                self.assertIn('datetime="2026-12-25"><bdi>2026-12-25</bdi></time> · ECB <time datetime="2026-12-24"', section)
                self.assertIn('55.1905 TRY', section)
                home = self.client.get(localized_url(lang, '/')).content.decode()
                self.assertIn('$14.46', home)
