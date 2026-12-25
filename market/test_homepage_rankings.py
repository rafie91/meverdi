import re
from django.test import TestCase
from edition.localized import LOCALES, localized_url


class HomepageRankingsTests(TestCase):
    def test_growing_regions_and_imports_rank_by_weight(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                page=self.client.get(localized_url(lang, '/')).content.decode()
                production=page.split('id="home-growing-regions">',1)[1].split('</section>',1)[0]
                self.assertEqual(re.findall(r'href="/(?:[a-z]{2}/)?markets/(?:#harvest-)?([a-z-]+)(?:/)?"', production),
                                 ['united-states','turkiye','iran','syria','china'])
                self.assertEqual(re.findall(r'<strong><bdi>([^<]+)</bdi> t</strong>',production),
                                 ['498,950','383,000','316,142','83,796','78,986'])
                self.assertIn(f'{localized_url(lang, "/markets/")}#harvest-china', production)
                imports=page.split('id="home-pistachio-imports">',1)[1].split('</section>',1)[0]
                self.assertEqual(re.findall(r'href="/(?:[a-z]{2}/)?markets/([a-z-]+)/"', imports),
                                 ['italy','turkiye'])
                weights=re.findall(r'<td>([0-9,]+\.[0-9]{2}) t</td>', imports)
                self.assertEqual([f'{float(x.replace(",","")):,.0f}' for x in weights],
                                 ['62,054','47,460','41,822','38,894','35,226'])

    def test_china_home_link_has_a_market_anchor(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                page = self.client.get(localized_url(lang, '/markets/')).content.decode()
                self.assertIn('id="harvest-china"', page)
