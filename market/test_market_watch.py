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
                for datum in ('$12.68','$15.00','$143.75 / 25 lb','€14.00/kg','2026-12-31','2026-12-17'):
                    self.assertIn(datum, part)
                self.assertIn('ams_2293_01708.pdf',part)
                self.assertIn('ismeamercati.it/ortofrutta/frutta-in-guscio',part)

    def test_market_cards_are_fixed_and_preserve_localized_links(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/')).content.decode()
                self.assertNotIn('data-market-options=',body)
                self.assertIn('$14.31',body)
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
                for ref in ('ams_2288_01712.pdf', 'O.17.12.2026.pdf'):
                    self.assertIn(ref, body)

    def test_china_shows_original_range_and_dated_conversion_only_on_prices_page(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                home = self.client.get(localized_url(lang, '/')).content.decode()
                self.assertNotIn('data-market="cn"', home)
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                china = body.split('id="cn">', 1)[1].split('</section>', 1)[0]
                for field in ('2026-12-31', '80–81 CNY/kg', '$12.00–12.15', 'sfgjnm.com', '7.0565 CNY', '2026-12-31'):
                    self.assertIn(field, china)

    def test_nizip_latest_preserves_distinct_grade_dates(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                section = body.split('id="nizip">',1)[1].split('</section>',1)[0]
                for field in ('2026-12-31','2026-12-30','2026-12-29','2026-12-28','2026-12-25','2026-12-23','2026-12-22','2026-12-21','741.81','693.84','1,570.39','1,993.71','1,229.96','636.41','654.46','514.97','620.18','775.00','630.00','1,670.10','1,768.36','1,948.73','1,750.00','1,989.51','$14.31'):
                    self.assertIn(field, section)

    def test_nizip_holiday_uses_previous_fixing_without_redating_quote(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                section = body.split('id="nizip">',1)[1].split('</section>',1)[0]
                self.assertIn('datetime="2026-12-25"><bdi>2026-12-25</bdi></time> · ECB <time datetime="2026-12-24"', section)
                self.assertIn('55.1905 TRY', section)
                home = self.client.get(localized_url(lang, '/')).content.decode()
                self.assertIn('$14.31', home)

    def test_turkish_price_search_copy_is_current_and_locale_scoped(self):
        from edition.build import nizip_observation_date, nizip_fx_date
        body = self.client.get('/tr/prices/').content.decode()
        year = nizip_observation_date()[:4]
        self.assertIn(f'<title>Antep Fıstığı Fiyatları {year} – Güncel Kg Fiyatı | MEVERDI</title>', body)
        self.assertIn('Nizip Ticaret Borsası Antep Fıstığı Fiyatları', body)
        self.assertIn('Nizip Ticaret Borsası, '+'.'.join(reversed(nizip_observation_date().split('-'))), body)
        self.assertIn('TL/kg (', body)
        self.assertIn('USD/kg)', body)
        self.assertIn('ECB kuru: '+'.'.join(reversed(nizip_fx_date(nizip_observation_date()).split('-'))), body)
        self.assertIn('rel="canonical"', body)
        self.assertNotIn('Nizip Ticaret Borsası Antep Fıstığı Fiyatları', self.client.get('/prices/').content.decode())

    def test_expanded_eu_buyer_guides_are_localized(self):
        for lang, marker in (('it', 'Checklist documentale per l’importatore italiano'), ('de', 'Dokumentencheck für den deutschen Importeur')):
            body = self.client.get(f'/{lang}/articles/eu-bulk-pistachio-import-requirements/').content.decode()
            self.assertIn(marker, body)
            self.assertIn('8 µg/kg', body)
        self.assertIn('Rechenbeispiel: Kosten je nutzbarem Kilogramm', self.client.get('/de/articles/compare-pistachio-export-grades/').content.decode())
        self.assertIn('Come qualificare un nuovo fornitore di pistacchi bio', self.client.get('/it/articles/organic-pistachio-lot-traceability/').content.decode())

    def test_masthead_date_updates_at_request_time_in_each_locale(self):
        from datetime import date
        from unittest.mock import patch
        from edition.home_calendar import SITE_TZ
        import re
        expected = {
            'en': 'Friday, 25 December 2026', 'fa': 'جمعه، ۲۵ دسامبر ۲۰۲۶',
            'tr': '25 Aralık 2026 Cuma', 'ar': 'الجمعة، ٢٥ ديسمبر ٢٠٢٦',
            'ru': 'Пятница, 25 декабря 2026', 'zh': '2026年12月25日 星期五',
            'it': 'Venerdì, 25 dicembre 2026', 'de': 'Freitag, 25. Dezember 2026',
        }
        for day in (date(2026, 12, 25), date(2027, 1, 1)):
            with patch('edition.home_calendar.timezone.localdate', return_value=day) as clock:
                for lang in ('en', *LOCALES):
                    for page in ('/', '/prices/'):
                        with self.subTest(day=day, lang=lang, page=page):
                            body = self.client.get(localized_url(lang, page)).content.decode()
                            match = re.search(r'<time class="edition-date" datetime="([^"]+)">([^<]+)</time>', body)
                            self.assertIsNotNone(match)
                            self.assertEqual(match.group(1), day.isoformat())
                            self.assertNotIn('<!--masthead-date-->', body)
                            if day.month == 12:
                                self.assertEqual(match.group(2), expected[lang])
                            elif lang == 'en':
                                self.assertEqual(match.group(2), 'Friday, 1 January 2027')
                clock.assert_any_call(timezone=SITE_TZ)

    def test_comparable_trends_and_prominent_newsletter(self):
        import re
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body=self.client.get(localized_url(lang,'/')).content.decode()
                cards=body.split('class="market-cards"',1)[1].split('</div>',1)[0]
                self.assertEqual(cards.count('class="market-product"'),4)
                self.assertEqual(cards.count('class="trend-line"'),3)
                ir=cards.split('data-market="ir"',1)[1].split('</a>',1)[0]
                self.assertIn('$12.99',ir)
                self.assertIn('2026-12-26',ir)
                self.assertNotIn('class="trend-line"',ir)
                self.assertEqual(body.count('id="newsletter"'),1)
                self.assertEqual(body.count('id="newsletter-footer"'),1)
                self.assertIn('class="feature-trend"',body)
                self.assertIn('741.81 TRY/kg',body)
                self.assertIn('+16.6% TRY',body)
                self.assertLess(body.index('id="newsletter"'),body.index('class="home-board"'))
                self.assertIn('property="og:title"',body)
                self.assertIn('property="og:image"',body)
                self.assertIn('name="twitter:card" content="summary_large_image"',body)
        self.assertIn('editorial-photo-eu-imports.webp',self.client.get('/de/articles/eu-bulk-pistachio-import-requirements/').content.decode())
        self.assertIn('editorial-photo-export-grades.webp',self.client.get('/de/articles/compare-pistachio-export-grades/').content.decode())

    def test_iran_profile_has_dated_province_data_and_distinct_metadata(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body=self.client.get(localized_url(lang,'/markets/iran/')).content.decode()
                self.assertIn('id="iran-production"',body)
                self.assertIn('600,000',body)
                self.assertIn('120,000',body)
                self.assertIn('id="iran-varieties"',body)
                self.assertIn('Crop_Estimate.pdf',body)
                self.assertIn('https://www.iranpistachio.org/en/pistachios/varieties',body)
                self.assertNotIn('<title>Iran | MEVERDI</title>',body)
                self.assertIn('property="og:image"',body)
                prices=self.client.get(localized_url(lang,'/prices/')).content.decode()
                self.assertIn('class="price-trend-cell"',prices)
                self.assertIn('class="fx-details"',prices)
        news=self.client.get('/news/').content.decode()
        articles=self.client.get('/articles/').content.decode()
        self.assertIn('Market news on harvests',news)
        self.assertIn('Practical guides and analysis on pistachio grades',articles)

    def test_spain_week50_with_unchanged_eur_quotes_and_dated_fx(self):
        from edition import build
        self.assertEqual(build.SPAIN_OBSERVATION_DATE, '2026-12-13')
        self.assertEqual(build.ECB_MARKET_FIXING['spain'], '2026-12-11')
        self.assertEqual(build.ECB_MARKET_FIXING['greece'], '2026-12-04')
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/prices/')).content.decode()
                spain = body.split('id="spain">',1)[1].split('</section>',1)[0]
                for field in ('50-2026-bolet', '2026-12-11', '1.0820 USD', '$6.06', '$10.28', '5.60', '9.50'):
                    self.assertIn(field, spain)

    def test_dec29_source_revisions_and_currency_fixing(self):
        from edition import build
        from edition.turkey_dashboard import observations
        series = build.NIZIP_HISTORY[('Boz kavlak','HMS')]
        self.assertEqual([v for d,v in series if d=='2026-12-28'], ['644.87'])
        self.assertEqual([v for d,v in series if d=='2026-12-29'],['654.46'])
        self.assertEqual(series[-2:], [('2026-12-30','636.41'), ('2026-12-31','741.81')])
        self.assertEqual(build.NIZIP_LATEST[('Boz kavlak','HTS')],('575.00','2026-12-29'))
        self.assertEqual(build.nizip_fx_date('2026-12-29'),'2026-12-29')
        self.assertEqual(build.nizip_fx_date('2026-12-28'),'2026-12-24')
        self.assertIn(('2026-12-28','82','83','https://www.sfgjnm.com/'),build.CHINA_HISTORY)
        self.assertEqual(build.CHINA_HISTORY[-1],('2026-12-30','80','82','https://www.sfgjnm.com/'))
        self.assertEqual(build.CHINA_QUOTE[:3],('2026-12-31','80','81'))
        self.assertEqual(build.CHINA_FIXING,'2026-12-31')
        self.assertEqual(build.nizip_fx_date('2026-12-31'),'2026-12-31')
        self.assertEqual(build.nizip_fx_date('2026-12-30'),'2026-12-29')
        rows = observations()
        def matches(market,product,method,day):
            return [r for r in rows if (r['market'],r['product'],r.get('method'),r['day']) == (market,product,method,day)]
        self.assertEqual([r['mean'] for r in matches('nizip','ANTEP BOZ KAVLAK FISTIK','HMS','2026-12-28')],['644.87'])
        self.assertEqual([r['trades'] for r in matches('nizip','ANTEP BOZ KAVLAK FISTIK','HMS','2026-12-29')],[12])
        self.assertEqual([r['mean'] for r in matches('gaziantep','ANTEP FISTIĞI KABUKLU',None,'2026-12-29')],['588.460'])
        self.assertEqual([r['mean'] for r in matches('sanliurfa','ANTEP FISTIGI 1.KAL','HMS','2026-12-29')],['850.00'])

    def test_dec30_exact_new_observations_and_usda_history(self):
        from edition import build
        from edition.turkey_dashboard import observations
        from edition.market_trends import series_for
        rows=[r for r in observations() if r['day']=='2026-12-30' and r['market']=='nizip']
        self.assertEqual(len(rows),8)
        exact={(r['product'],r['method']):(r['mean'],r['kg'],r['trades']) for r in rows}
        self.assertEqual(exact[('ANTEP BOZ KAVLAK FISTIK','HMS')],('636.41','10899.93',13))
        self.assertEqual(exact[('ANTEP ANA ÇITLAK KAVRULMUŞ FISTIK','HTS')],('1100.00','790.00',1))
        self.assertEqual(exact[('ANTEP BOZ KAVLAK FISTIK 2.KALİTE','HTS')],('550.00','4650.00',1))
        self.assertEqual(exact[('ANTEP ÇITLAK KAVLAK FISTIK','HMS')],('900.00','880.00',3))
        self.assertEqual(exact[('ANTEP KAVRULMUŞ İÇ FISTIK KIRMIZI','HTS')],('1800.00','4900.00',1))
        for quote in build.western_quotes()['us']:
            self.assertEqual(quote[2],'2026-12-31')
            currency,series=series_for('us',quote)
            self.assertEqual(currency,'USD')
            self.assertEqual([d for d,v in series],['2026-12-18','2026-12-22','2026-12-23','2026-12-29','2026-12-30','2026-12-31'])
            self.assertEqual(series[-1][1],series[-2][1])
        for lang in ('en', *LOCALES):
            body=self.client.get(localized_url(lang,'/prices/')).content.decode()
            us=body.split('id="us">',1)[1].split('</section>',1)[0]
            self.assertIn('ams_2293_01708.pdf',us)
            self.assertIn('ams_2288_01712.pdf',us)
            self.assertIn('2026-12-31',us)
            self.assertIn('0.0% USD',us)

    def test_dec31_revised_nizip_and_holiday_gaziantep_snapshots(self):
        from edition.turkey_dashboard import observations
        rows=[r for r in observations() if r['market']=='nizip' and r['day']=='2026-12-31']
        self.assertEqual(len(rows),5)
        values={r['product']:(r['mean'],r['kg'],r['trades'],r['method']) for r in rows}
        self.assertEqual(values['ANTEP BOZ KAVLAK FISTIK'],('741.81','66404.94',28,'HMS'))
        self.assertEqual(values['ANTEP KIRMIZI KABUKLU FISTIK'],('693.84','47445.10',14,'HMS'))
        self.assertEqual(values['ANTEP BOZ İÇ FISTIK 1.KALİTE'],('1993.71','2072.12',2,'HMS'))
        self.assertEqual(values['ANTEP MEVERDİ İÇ FISTIK'],('1570.39','3948.88',10,'HMS'))
        self.assertEqual(values['SİİRT BOZ KAVLAK FISTIK'],('1229.96','22250.00',10,'HMS'))
        gaz=[r for r in observations() if r['market']=='gaziantep' and r['day']=='2026-12-30']
        self.assertEqual({r['product']:r['mean'] for r in gaz},{'ANTEP FISTIĞI BOZ İÇ':'1841.170','ANTEP FISTIĞI KABUKLU':'639.140'})
        self.assertTrue(all(r['method'] is None and r['low'] is None and r['high'] is None for r in gaz))
