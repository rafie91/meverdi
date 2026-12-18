from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import path
from market import views
from edition import views as edition

class StaticSitemap(Sitemap):
    protocol="https"
    def items(self): return list(edition.pages)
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
               '/products/': 'products', '/advertise/': 'advertise'}
urlpatterns = [
    path(url.lstrip("/"), edition.edition_page, name=route_names.get(url))
    for url in edition.pages
] + [
    path("assets/<str:name>", edition.asset, name="edition_asset"),
    path("admin/",admin.site.urls),
    path("prices/<slug:slug>/",views.series,name="series"),
    path("prices/<slug:slug>/data.csv",views.series_csv,name="series_csv"),
    path("news/<slug:slug>/",views.article,name="article"),
    path("robots.txt",views.robots,name="robots"),
    path("sitemap.xml",public_sitemap,name="sitemap"),
]
