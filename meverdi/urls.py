from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import path, reverse
from market import views

class StaticSitemap(Sitemap):
    protocol="https"
    def items(self): return ["home","prices","news","sources","methodology"]
    def location(self,item): return reverse(item)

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

urlpatterns=[
    path("admin/",admin.site.urls),
    path("",views.home,name="home"),
    path("prices/",views.prices,name="prices"),
    path("prices/<slug:slug>/",views.series,name="series"),
    path("prices/<slug:slug>/data.csv",views.series_csv,name="series_csv"),
    path("news/",views.news,name="news"),
    path("news/<slug:slug>/",views.article,name="article"),
    path("sources/",views.sources,name="sources"),
    path("methodology/",views.methodology,name="methodology"),
    path("robots.txt",views.robots,name="robots"),
    path("sitemap.xml",public_sitemap,name="sitemap"),
]
