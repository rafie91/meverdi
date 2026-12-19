from datetime import timedelta
from html.parser import HTMLParser
from urllib.parse import urlsplit
from edition.localized import LOCALES, localized_url
from edition.localized_editorial import public_paths
from django.test import TestCase, override_settings
from django.utils import timezone
from market.models import Article
from edition.views import pages, assets


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if 'id' in data:
            self.ids.add(data['id'])
        for key in ('src', 'href'):
            url = data.get(key, '')
            if url.startswith(('/', '#')):
                self.targets.append(url)


class EditionTests(TestCase):
    @override_settings(PUBLIC_INDEXING=False, SITE_URL='https://meverdi.com')
    def test_all_pages_and_links(self):
        parsed = {}
        routes = set(pages) | {localized_url(lang, page) for lang, page in public_paths(LOCALES)}
        for url in sorted(routes):
            res = self.client.get(url)
            self.assertContains(res, 'noindex,nofollow', count=1)
            self.assertContains(res, 'rel="canonical" href="https://meverdi.com' + url + '"')
            self.assertNotContains(res, '<!--published-updates-->')
            parsed[url] = Links()
            parsed[url].feed(res.content.decode())
        for url, parser in parsed.items():
            for target in parser.targets:
                route, fragment = urlsplit(target).path, urlsplit(target).fragment
                if route.startswith('/assets/'):
                    self.assertIn(route[8:], assets)
                    continue
                self.assertIn(route or url, routes)
                if fragment:
                    self.assertIn(fragment, parsed[route or url].ids, f'{url} links to {target}')

    def test_assets_and_csv(self):
        for name, (data, mime) in assets.items():
            res = self.client.get('/assets/' + name)
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res['Content-Type'], mime)
            self.assertEqual(res.content, data)
        self.assertContains(self.client.get('/assets/MEVERDI-pistachio-trade.csv'),
                            'Italy,Imports,Spain,2025,080250,45183480,3172950')
        for url in ('/assets/build.py', '/assets/.env', '/markets/nonexistent/', '/news/unknown/'):
            self.assertEqual(self.client.get(url).status_code, 404)

    @override_settings(PUBLIC_INDEXING=True)
    def test_indexing_policy(self):
        self.assertNotContains(self.client.get('/articles/'), 'noindex')
        sitemap = self.client.get('/sitemap.xml')
        for url in pages:
            self.assertContains(sitemap, url + '</loc>')

    def test_public_editorial_content(self):
        entry = Article.objects.create(slug='editorial-entry', title='Newly edited report',
            summary='A reviewed report', body='Report body', byline='Editor',
            source_url='https://example.org/', category='news')
        for published, visible in [(None, False), (timezone.now()+timedelta(days=3), False),
                                   (timezone.now()-timedelta(hours=1), True)]:
            entry.published_at = published
            entry.save()
            for url in ['/', '/news/']:
                self.assertEqual(entry.title in self.client.get(url).content.decode(), visible)
            self.assertEqual(self.client.get(entry.get_absolute_url()).status_code,
                             200 if visible else 404)
