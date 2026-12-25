from django.test import TestCase
from edition.localized import LOCALES, localized_url

class NizipNewsDec25Tests(TestCase):
    def test_news_available_in_all_editions(self):
        slug = 'nizip-boz-prices-24-december-2026'
        for lang in ('en', *LOCALES):
            with self.subTest(lang=lang):
                route=localized_url(lang, '/news/'+slug+'/')
                article=self.client.get(route)
                self.assertEqual(article.status_code,200)
                self.assertContains(article,'niziptb.org.tr/tr/fiyat-bulteni?tur=gunluk')
                self.assertContains(article,'24 Dec 2026')
                self.assertContains(self.client.get(localized_url(lang,'/news/')),route)
                self.assertContains(self.client.get(localized_url(lang,'/')),route)
