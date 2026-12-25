import re
from html import unescape

from django.test import TestCase, override_settings
from edition.build import IRAN_FX, nizip_observation_date
from edition.localized import LABELS, LANG_TAG, localized_url
from edition.market_landing_copy import EN, LOCALED, MARKET_PUBLIC_PATHS, PRICE_PATHS


@override_settings(PUBLIC_INDEXING=True, SITE_URL='https://meverdi.com')
class MarketLandingTests(TestCase):
    def test_market_landings_have_self_canonical_reciprocal_alternates_sitemap_and_correct_direction(self):
        sitemap = self.client.get('/sitemap.xml', secure=True).content.decode()
        for path in MARKET_PUBLIC_PATHS:
            expected = {
                LANG_TAG.get(lang, lang): 'https://meverdi.com' + localized_url(lang, path)
                for lang in LABELS
            }
            expected['x-default'] = 'https://meverdi.com' + path
            market = 'iran' if path == PRICE_PATHS['iran'] else 'nizip' if path == PRICE_PATHS['nizip'] else 'italy'
            for lang in LABELS:
                with self.subTest(path=path, lang=lang):
                    url = localized_url(lang, path)
                    response = self.client.get(url, secure=True)
                    self.assertEqual(response.status_code, 200)
                    head, body = response.content.decode().split('</head>', 1)
                    self.assertIn(f'rel="canonical" href="https://meverdi.com{url}"', head)
                    self.assertEqual(dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', head)), expected)
                    self.assertIn(f'{url}</loc>', sitemap)
                    if path=='/markets/iran/':
                        from edition.iran_profile import TITLE,translations
                        title=TITLE if lang=='en' else translations(lang)[TITLE]
                    else:
                        title = EN[market + '_title'] if lang == 'en' else LOCALED[lang][market + '_title']
                    self.assertIn(title, unescape(head))
                    if lang in ('fa', 'ar'):
                        self.assertIn('dir="rtl"', head)

    def test_landing_tables_are_same_as_hub_and_date_is_observation(self):
        for lang in LABELS:
            hub_url = localized_url(lang, '/prices/')
            hub = self.client.get(hub_url, secure=True).content.decode()
            for market, path in PRICE_PATHS.items():
                with self.subTest(market=market, lang=lang):
                    landing_url = localized_url(lang, path)
                    self.assertIn(f'href="{landing_url}"', hub)
                    self.assertIn(f'href="#{market}"', hub)
                    body = self.client.get(landing_url, secure=True).content.decode()
                    block = rf'<section class="datablock" id="{market}">.*?(<table>.*?</table>).*?</section>'
                    self.assertEqual(re.search(block, hub, re.S).group(1), re.search(block, body, re.S).group(1))
                    day = max(IRAN_FX)[0] if market == 'iran' else nizip_observation_date()
                    self.assertIn(f'<time datetime="{day}"><bdi>{day}</bdi></time>', body)
                    self.assertNotIn('<section class="datablock" id="spain">', body)

    def test_bronte_page_retains_market_profile_and_protected_origin_sources(self):
        for lang in LABELS:
            with self.subTest(lang=lang):
                body = self.client.get(localized_url(lang, '/markets/italy/'), secure=True).content.decode()
                self.assertIn('id="bronte"', body)
                self.assertIn('id="customs"', body)
                self.assertIn('https://eur-lex.europa.eu/eli/reg_impl/2017/332/oj/eng', body)
                self.assertIn('https://eur-lex.europa.eu/eli/reg_impl/2021/474/oj/eng', body)
                self.assertIn(localized_url(lang, '/prices/') + '#it', body)
                self.assertIn(localized_url(lang, '/news/sicily-origin/'), body)
