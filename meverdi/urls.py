from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import path
from market import newsletter, views, price_alerts
from edition import views as edition
from edition.localized import LOCALES, localized_url
from edition.localized_editorial import public_paths

class StaticSitemap(Sitemap):
    protocol="https"
    def items(self): return list(edition.pages) + [localized_url(lang, page) for lang, page in public_paths(LOCALES)]
    def location(self,item): return item

class SeriesSitemap(Sitemap):
    protocol="https"
    def items(self): return views.visible_series().order_by("slug")

class ArticleSitemap(Sitemap):
    protocol="https"
    def items(self): return views.visible_articles().order_by("slug")
    def lastmod(self,obj): return obj.updated_at

def public_sitemap(request):
    from django.http import Http404
    if not settings.PUBLIC_INDEXING: raise Http404
    return sitemap(request,sitemaps={"pages":StaticSitemap,"series":SeriesSitemap,"articles":ArticleSitemap})

route_names = {'/': 'home', '/prices/': 'prices', '/news/': 'news',
               '/sources/': 'sources', '/methodology/': 'methodology',
               '/articles/': 'articles', '/trade/': 'trade', '/markets/': 'markets',
               '/products/': 'products', '/events/': 'events', '/advertise/': 'advertise', '/about/': 'about'}
urlpatterns = [
    path(url.lstrip("/"), edition.edition_page, name=route_names.get(url))
    for url in edition.pages
] + [
    *[path(localized_url(lang, page).lstrip("/"), edition.localized_page, {"lang": lang, "page": page})
      for lang, page in public_paths(LOCALES)],
    path("assets/<str:name>", edition.asset, name="edition_asset"),
    path("admin/",admin.site.urls),
    path("newsletter/subscribe/", newsletter.subscribe, name="newsletter_subscribe"),
    path("newsletter/confirm/", newsletter.confirm, name="newsletter_confirm"),
    path("newsletter/unsubscribe/", newsletter.unsubscribe, name="newsletter_unsubscribe"),
    path("price-alert/subscribe/", price_alerts.subscribe, name="price_alert_subscribe"),
    path("price-alert/confirm/", price_alerts.confirm, name="price_alert_confirm"),
    path("price-alert/unsubscribe/", price_alerts.unsubscribe, name="price_alert_unsubscribe"),
    path("prices/<slug:slug>/",views.series,name="series"),
    path("prices/<slug:slug>/data.csv",views.series_csv,name="series_csv"),
    path("news/<slug:slug>/",views.article,name="article"),
    path("robots.txt",views.robots,name="robots"),
    path("sitemap.xml",public_sitemap,name="sitemap"),
]
