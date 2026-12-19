import re
from django.test import TestCase
from edition.localized import LOCALES, localized_url


class HomepageRankingsTests(TestCase):
    def test_growing_regions_and_imports_rank_by_weight(self):
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                page=self.client.get(localized_url(lang, '/')).content.decode()
                production=page.split('id="home-growing-regions">',1)[1].split('</section>',1)[0]
                self.assertEqual(re.findall(r'href="/markets/([a-z-]+)/"', production),
                                 ['iran','spain','australia','italy','argentina'])
                self.assertEqual(re.findall(r'<strong><bdi>([^<]+)</bdi> t</strong>',production),
                                 ['316,142','24,201','4,450','4,119'])
                self.assertNotIn('10,000 ha', production)
                imports=page.split('id="home-pistachio-imports">',1)[1].split('</section>',1)[0]
                self.assertEqual(re.findall(r'href="/markets/([a-z-]+)/"', imports),
                                 ['italy','turkiye','spain','australia','greece'])
                self.assertEqual(re.findall(r'<td>([0-9,]+) t</td>', imports),
                                 ['47,460','38,894','23,477','2,404','1,822'])
