import re
from django.test import TestCase
from edition.localized import LOCALES, localized_url
from edition.buyer_guides import BUYER_GUIDE_TEXT


class BuyerGuidesAndTradeTests(TestCase):
    def test_buying_guides_have_locale_routes_and_distinct_covers(self):
        for lang in ('en','de','tr','fa'):
            with self.subTest(lang=lang):
                prices = self.client.get(localized_url(lang, '/prices/')).content.decode()
                archive = self.client.get(localized_url(lang, '/articles/')).content.decode()
                self.assertIn('id="price-buyer-title"', prices)
                for slug, entry in BUYER_GUIDE_TEXT[lang].items():
                    href = localized_url(lang, f'/articles/{slug}/')
                    self.assertIn(f'href="{href}"', prices)
                    self.assertIn(f'href="{href}"', archive)
                    item = self.client.get(href)
                    self.assertContains(item, entry['title'])
                    self.assertContains(item, 'editorial-photo yield-guide' if slug.startswith('shell-') else 'editorial-photo receipt-guide')
        russian = self.client.get('/ru/prices/').content.decode()
        self.assertNotIn('id="price-buyer-title"', russian)

    def test_homepage_drops_only_the_explanatory_note(self):
        for lang in ('en',*LOCALES):
            with self.subTest(lang=lang):
                page = self.client.get(localized_url(lang, '/')).content.decode()
                market = page.split('id="market-heading"',1)[1].split('</section>',1)[0]
                self.assertEqual(market.count('data-market-options='), 0)
                self.assertEqual(market.count('data-market='), 4)
                self.assertIn('class="benchmark-note"',market)
                self.assertNotIn('class="details"', market)
                self.assertIn('<time datetime=', market)

    def test_trade_tables_rank_rows_by_latest_tonnage(self):
        for lang in ('en',*LOCALES):
            with self.subTest(lang=lang):
                page = self.client.get(localized_url(lang,'/trade/')).content.decode()
                checks={'imports':[2], 'exports':[2], 'iran-monthly-shipments':[1,None],
                        'partners':[2], 'shipments':[2,2], 'crop':[2]}
                for anchor, cols in checks.items():
                    section=page.split(f'id="{anchor}">',1)[1].split('</section>',1)[0]
                    tables=re.findall(r'<tbody>(.*?)</tbody>', section, re.S)
                    self.assertEqual(len(tables),len(cols),anchor)
                    for table,col in zip(tables,cols):
                        if col is None:
                            self.assertEqual(table.count('<tr>'),1)
                            continue
                        weights=[]
                        for row in re.findall(r'<tr>(.*?)</tr>',table,re.S):
                            cell=re.findall(r'<td>(.*?)</td>',row,re.S)[col]
                            n=re.sub(r'<[^>]+>','',cell).strip()
                            weights.append(float(n.replace(',','')) if n!='—' else -1)
                        self.assertEqual(weights,sorted(weights,reverse=True),anchor)
                self.assertEqual(page.count('<tfoot>'),3)
