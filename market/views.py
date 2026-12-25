import csv, json
from datetime import timedelta
from .charts import make_chart
from django.conf import settings
from django.db.models import Max
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from .models import Source, Series, Observation, Article

def visible_observations():
    return Observation.objects.filter(status="published", published_at__lte=timezone.now(), series__source__rights="approved").select_related("series","series__source")

def visible_series():
    return Series.objects.filter(pk__in=visible_observations().values("series_id")).select_related("source")

def visible_articles():
    return Article.objects.filter(published_at__lte=timezone.now())

def show(request, page, title, description, **data):
    canonical = settings.SITE_URL + request.path
    graph = [{"@type":"Organization","@id":settings.SITE_URL+"/#publisher","name":"MEVERDI","url":settings.SITE_URL+"/"},
             {"@type":"WebSite","@id":settings.SITE_URL+"/#website","name":"MEVERDI","url":settings.SITE_URL+"/","publisher":{"@id":settings.SITE_URL+"/#publisher"}}]
    graph.extend(data.pop("structured",[]))
    schema = json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    from edition.social import social_values
    social=social_values(request.path,title,description)
    if page=='article':
        social['type']='article'
    return render(request,"market.html",dict(page=page,title=title,description=description,canonical=canonical,social=social,
        indexable=settings.PUBLIC_INDEXING, schema=schema, **data))

def home(request):
    return show(request,"home","Global pistachio prices, news and market data",
                "Pistachio market intelligence: source-attributed prices, crop reports and international trade analysis.",
                observations=visible_observations()[:8], articles=visible_articles().order_by("-published_at")[:5])

def prices(request):
    return show(request,"prices","Pistachio prices by origin and grade",
                "Explore distinct pistachio price series by origin, product, grade, market and price basis.",
                series_list=visible_series().order_by("origin","title"))

def series(request,slug):
    s=get_object_or_404(visible_series(),slug=slug)
    observations=visible_observations().filter(series=s)
    period=request.GET.get('period','365')
    if period not in ('30','90','365'): period='365'
    latest=observations.aggregate(last=Max('observed_on'))['last']
    selected=list(observations.filter(observed_on__gte=latest-timedelta(days=int(period)-1))[:365])
    chart=make_chart(selected)
    url=settings.SITE_URL+s.get_absolute_url()
    schema={"@type":"Dataset","name":s.title,"description":s.description or s.title,"url":url,
            "creator":{"@id":settings.SITE_URL+"/#publisher"},"isBasedOn":s.source.url,
            "distribution":{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":settings.SITE_URL+reverse("series_csv",args=[slug])}}
    return show(request,"series",s.title,s.description or ("Historical "+s.title+" price observations."),series=s,
                observations=selected,chart=chart,period=period,structured=[schema])

def series_csv(request,slug):
    s=get_object_or_404(visible_series(),slug=slug)
    response=HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"]=f'attachment; filename="{s.slug}.csv"'
    writer=csv.writer(response)
    writer.writerow(["observed_on","origin","product_form","variety","grade","size","market","basis","kind","currency","unit","low","high","average","volume_kg","source_url","source_reference"])
    def safe(v):
        return "'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v
    for o in visible_observations().filter(series=s).order_by("observed_on"):
        writer.writerow([safe(v) for v in [o.observed_on,s.origin,s.product_form,s.variety,s.grade,s.size,s.market,s.basis,s.kind,s.currency,s.unit,o.low,o.high,o.average,o.volume_kg,o.source_url,o.source_reference]])
    return response

def news(request):
    return show(request,"news","Pistachio market news and analysis","Source-attributed reports on pistachio crops, trade and prices.",
                articles=visible_articles().order_by("-published_at")[:100])

def article(request,slug):
    a=get_object_or_404(visible_articles(),slug=slug)
    schema={"@type":"NewsArticle" if a.category=="news" else "Article","headline":a.title,"description":a.summary,
        "datePublished":a.published_at.isoformat(),"dateModified":a.updated_at.isoformat(),
        "author":{"@type":"Person","name":a.byline},"publisher":{"@id":settings.SITE_URL+"/#publisher"},
        "mainEntityOfPage":settings.SITE_URL+a.get_absolute_url(),"citation":a.source_url}
    return show(request,"article",a.title,a.summary,article=a,structured=[schema])

def sources(request):
    return show(request,"sources","Pistachio market data sources","Source registry for transaction prices, wholesale quotes and trade statistics.",
                sources=Source.objects.order_by("category","name"))

def methodology(request):
    return show(request,"methodology","Price methodology and editorial policy","How MEVERDI separates market prices, offers and trade unit values.")

def robots(request):
    rules="User-agent: *\nDisallow: /admin/\n" if settings.PUBLIC_INDEXING else "User-agent: *\nDisallow: /\n"
    if settings.PUBLIC_INDEXING:
        rules+="Sitemap: "+settings.SITE_URL+"/sitemap.xml\n"
    return HttpResponse(rules,content_type="text/plain")
