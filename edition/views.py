"""Serve the reviewed edition without changing the editorial database or source rights."""
import json

from django.conf import settings
from django.utils.cache import add_never_cache_headers
from django.http import Http404, HttpResponse
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_safe
from django.views.decorators.cache import cache_control

from market import views as market
from .build import base, pages, generated_assets, briefList, news, path
from .localized import localized_page, language_picker, alternates
from .editorial_photos import EDITORIAL_PHOTOS

# Explicit list of public assets. Never resolve a file name supplied by a visitor.
files = {
    'DMSans_400Regular.woff2': 'font/woff2',
    'Vazirmatn.woff2': 'font/woff2',
    'Vazirmatn-OFL.txt': 'text/plain; charset=utf-8',
    'DMSans_700Bold.woff2': 'font/woff2',
    'Headline.woff2': 'font/woff2',
    'Lora-OFL.txt': 'text/plain; charset=utf-8',
    'dm-sans-OFL.txt': 'text/plain; charset=utf-8',
    'mark.svg': 'image/svg+xml',
    'orchard.webp': 'image/webp',
    'fields.webp': 'image/webp',
    'produce.webp': 'image/webp',
    'press.js': 'text/javascript; charset=utf-8',
    'press.css': 'text/css; charset=utf-8',
    'aranik-kernel.webp': 'image/webp',
    'aranik-paste.webp': 'image/webp',
    'aranik-mark.webp': 'image/webp',
}
files.update({photo['file']: 'image/webp' for photo in EDITORIAL_PHOTOS.values()})
assets = {n: ((base / 'assets' / n).read_bytes(), t) for n, t in files.items()}
assets['index.js'] = (generated_assets['index.js'], 'text/javascript; charset=utf-8')
csv_name = 'MEVERDI-pistachio-trade.csv'
assets[csv_name] = (generated_assets[csv_name], 'text/csv; charset=utf-8')


@require_safe
@cache_control(public=True, max_age=300)
def asset(request, name):
    if name not in assets:
        raise Http404
    content, mime = assets[name]
    response = HttpResponse(content, content_type=mime)
    if name == csv_name:
        response['Content-Disposition'] = 'attachment; filename="MEVERDI-pistachio-trade.csv"'
    return response


def additional_publications(url):
    """Retain the data-driven public links. Never include drafts or the discovery queue."""
    if url == '/':
        # The front page uses one chronological news feed instead of two competing lists.
        curated = {path(row): row for row in news if row['slug'] != 'spain-orchards'}
        entries = market.visible_articles().filter(category='news').order_by('-published_at', '-pk')[:5]
        for entry in entries:
            public_path = entry.get_absolute_url()
            if public_path != '/news/spain-orchards/':
                curated[public_path] = {
                    'slug': entry.slug, 'kind': 'news',
                    'date': entry.published_at.date().isoformat(),
                    'title': entry.title, 'region': 'News', 'published': True,
                }
        return briefList(sorted(curated.values(), key=lambda row: (row.get('publication_date', row['date']), row.get('published', False)), reverse=True)[:3])
    if url in ('/news/', '/articles/'):
        entries = market.visible_articles().order_by('-published_at')
        if url == '/articles/':
            entries = entries.exclude(category='news')
        elif url == '/news/':
            entries = entries.filter(category='news')
        entries = entries[:100]
        heading = 'From the newsroom'
        items = ((a.get_absolute_url(), a.published_at.strftime('%d %b %Y'), a.title) for a in entries)
    else:
        return ''
    links = format_html_join('', '<a href="{}"><div>{}</div><h3>{}</h3></a>', items)
    if not links:
        return ''
    return format_html(
        '<section style="margin:28px 0"><div class="sectionhead"><h2>{}</h2></div>'
        '<div class="feed">{}</div></section>', heading, links,
    )


@require_safe
def edition_page(request):
    url = request.path_info
    if url not in pages:
        raise Http404
    if url.startswith('/news/') and url != '/news/':
        slug = url.strip('/').split('/')[-1]
        if market.visible_articles().filter(slug=slug).exists():
            return market.article(request, slug)
    headers = format_html('<link rel="canonical" href="{}{}">', settings.SITE_URL, url)
    if not settings.PUBLIC_INDEXING:
        headers += '<meta name="robots" content="noindex,nofollow">'
    if settings.PUBLIC_INDEXING:
        headers += alternates(settings.SITE_URL, url)
    if url == '/':
        site = {'@context': 'https://schema.org', '@type': 'WebSite',
                'name': 'MEVERDI', 'alternateName': 'meverdi.com',
                'url': settings.SITE_URL.rstrip('/') + '/'}
        headers += format_html('<script type="application/ld+json">{}</script>',
                               mark_safe(json.dumps(site).replace('<', r'\u003c')))
    body = pages[url].replace('<!--page-headers-->', headers)
    body = body.replace('<!--language-picker-->', language_picker('en', url))
    from .home_calendar import masthead_date_markup
    body = body.replace('<!--masthead-date-->', masthead_date_markup('en'))
    from .social import edition_social
    body = body.replace('<!--social-meta-->', edition_social(url,url))
    if '<!--published-updates-->' in body:
        body = body.replace('<!--published-updates-->', additional_publications(url))
    if url == '/':
        from .home_calendar import render_home_calendar
        body = body.replace('<!--home-calendar-->', render_home_calendar(request, 'en'))
    from market.newsletter import form_markup
    if url in ('/', '/prices/'):
        place = 'home' if url == '/' else 'prices'
        if url == '/':
            body = body.replace('<!--newsletter-home-top-->', form_markup(request, 'en', place, top=True))
            body = body.replace('<!--newsletter-home-->', form_markup(request, 'en', place, anchor='newsletter-footer'))
        else:
            body = body.replace('<!--newsletter-prices-->', form_markup(request, 'en', place))

    if url in ('/prices/', '/prices/nizip/'):
        from .turkey_dashboard import panel, latest_weekly_url
        from market.price_alerts import form_markup as alert_form
        if url == '/prices/':
            body=body.replace('<!--turkey-compare-summary-->',panel('en',summary=True,weekly_url=latest_weekly_url()))
            body=body.replace('<!--price-alert-prices-->',alert_form(request,'en'))
        else:
            body=body.replace('<!--turkey-compare-full-->',panel('en',weekly_url=latest_weekly_url()))
            body=body.replace('<!--price-alert-nizip-->',alert_form(request,'en','nizip'))
    response = HttpResponse(body)
    if url in ('/', '/prices/', '/prices/nizip/'):
        add_never_cache_headers(response)
    return response
