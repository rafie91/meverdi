from pathlib import Path
from io import StringIO
from decimal import Decimal
from random import Random
import json,html,csv,datetime,re,unicodedata
from .content import NEWS,ARTICLES
from .about import ABOUT_PATH, COPY as ABOUT_COPY
from .buyer_guides import BUYER_GUIDE_ART, BUYER_GUIDE_SOURCES
from .editorial_series import SERIES_SLUGS, SERIES_TOPICS, SERIES_REFS
from .editorial_photos import EDITORIAL_PHOTOS
from .market_landing_copy import EN as MARKET_COPY, PRICE_PATHS, BRONTE_SOURCES
from . import features
from .figures import regions,session,shipments,forms,crop,products
from .events import calendar_markup, TITLE as EVENTS_TITLE, INTRO as EVENTS_INTRO
from .harvest import YEAR, HARVEST, HARVEST_SOURCE, HARVEST_INTRO, HARVEST_NOTE, EXTRA_REGIONS, SUPPLEMENTARY_SOURCES
base=Path(__file__).resolve().parent
pages = {}
generated_assets = {}
refs=json.loads((base/'sources.json').read_text())
refs.update(SERIES_REFS)
from .iran_news import NEWS_REFS
refs.update(NEWS_REFS)
from .daily_news_20261225 import DAILY_REFS
refs.update(DAILY_REFS)
from .daily_news_20261226 import DAILY_REFS as DAY26_REFS
refs.update(DAY26_REFS)
from .daily_news_20261227 import DAILY_REFS as DAY27_REFS
refs.update(DAY27_REFS)
from .daily_news_20261228 import DAILY_REFS as DAY28_REFS
refs.update(DAY28_REFS)
from .daily_news_20261229 import DAILY_REFS as DAY29_REFS
refs.update(DAY29_REFS)
from .daily_news_20261230 import DAILY_REFS as DAY30_REFS
refs.update(DAY30_REFS)
from .daily_news_20261231 import DAILY_REFS as DAY31_REFS
refs.update(DAY31_REFS)
from .daily_news_20270101 import DAILY_REFS as JAN1_REFS
refs.update(JAN1_REFS)
from .turkey_weekly import WEEKLY_REFS, WEEKLY_CHART, WEEKLY_SLUG
refs.update(WEEKLY_REFS)
BUYER_GUIDE_ART={**BUYER_GUIDE_ART,"weekly-nizip-w52":WEEKLY_CHART}
trade=json.loads((base/'trade.json').read_text())
stories={x['slug']:x for x in NEWS+ARTICLES}
news=sorted(NEWS,key=lambda x:x['date'],reverse=True)
def esc(s):return html.escape(str(s),quote=True)
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def date(s):return datetime.date.fromisoformat(s).strftime('%d %b %Y').lstrip('0')
def path(s):return '/'+s['kind']+'/'+s['slug']+'/'
def ic(name):
    paths={'search':'<circle cx="10.3" cy="10.3" r="7.4"/><path d="m16 16 5 5"/>','close':'<path d="m5 5 14 14M5 19 19 5"/>','world':'<circle cx="12" cy="12" r="9.6"/><ellipse cx="12" cy="12" rx="4.5" ry="9.6"/><path d="M2 12h20M4 6.5q8 3 16 0M4 17.5q8-3 16 0"/>','data':'<path d="M3 3v17h18M6 16l5-6 4 3 6-8"/>','menu':'<path d="M3 5h18M3 12h18M3 19h18"/>','mail':'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m3 6 9 7 9-7"/>','copy':'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>'}
    return '<svg class="ico" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+paths[name]+'</svg>'
def pic(n, *, article=False):
    if not n: return ''
    if n in EDITORIAL_PHOTOS:
        photo=EDITORIAL_PHOTOS[n]
        alt=photo['labels']['en']
        loading='fetchpriority="high"' if article else 'loading="lazy"'
        return (f'<span class="photo editorial-photo {n}">'
                f'<img src="/assets/{esc(photo["file"])}" width="{photo["width"]}" height="{photo["height"]}" '
                f'alt="{esc(alt)}" {loading} decoding="async"></span>')
    art = BUYER_GUIDE_ART.get(n)
    if art:
        return (f'<span class="photo buyer-illustration {n}" aria-hidden="true">'
                f'<svg viewBox="0 0 600 300" width="600" height="300" preserveAspectRatio="xMidYMid slice">{art}</svg></span>')
    return f'<span class="photo {n}" aria-hidden="true"><i></i></span>'
def photo_caption(n):
    photo=EDITORIAL_PHOTOS[n]
    label = f' · <span>{esc(photo["labels"]["en"])}</span>' if photo.get("resized") else ''
    resized = ' · <span>Resized for web</span>' if photo.get("resized") else ''
    return (f'<span>Reference photo</span>{label} · <a href="{esc(photo["page"])}" rel="noopener">{esc(photo["artist"])}</a>'
            f' · <a href="{esc(photo["license_url"])}" rel="noopener">{esc(photo["license"])}</a>{resized}')

def src(k,short=False):
    a,b,c,url=refs[k]
    return f'<a class="cite" rel="noopener noreferrer" target="_blank" href="{esc(url)}">{esc(a)}'+('' if short else f' · {esc(b)} · {esc(c)}')+'</a>'
def cited(keys):
    return '<ul class="citations">'+''.join('<li>'+src(k)+'</li>' for k in (keys.split() if type(keys)==str else keys))+'</ul>'
def dataNote(keys):
    return '<div class="datanote"><b>Sources</b> '+''.join(src(k) for k in keys.split())+'</div>'
def meta(s):
    label="World" if s['region']=='Global' else s['region']
    if s['topic']=='Andalusia':label='Andalusia'
    return f'<div class="meta"><b>{esc(label)}</b><span>{esc(s["topic"] if s["kind"]=="articles" else date(s["date"]))}</span></div>'
def card(s,style='',teaser=False):
    if type(s)==str:s=stories[s]
    return f'<a class="story {style}" href="{path(s)}">{pic(s["photo"])}<div class="blurb">{meta(s)}<h3>{esc(s["title"])}</h3>'+('<p>'+esc(s['deck'])+'</p>' if teaser else '')+'</div></a>'
def section(title,link='',label='View all',tag='h2',id=''):
    return f'<div class="sectionhead"'+(f' id="{id}"' if id else '')+f'><{tag}>{title}</{tag}>'+ (f'<a href="{link}">{label}</a>' if link else '')+'</div>'
def briefList(rows):
    return '<div class="feed">'+''.join(f'<a href="{path(s)}"><div><time datetime="{s["date"]}">{date(s["date"])}</time><b>{esc(s["region"])}</b></div><h3>{esc(s["title"])}</h3></a>' for s in rows)+'</div>'
def title(k,name,sub):
    return f'<header class="intro"><div class="kicker">{k}</div><h1>{name}</h1><p>{sub}</p></header>'
def change(current,last):
    if current is None or not last:return '—'
    n=100*(current/last-1)
    return f'<span class="{"pos" if n>=0 else "neg"}">{n:+.1f}%</span>'
def table(heads,rows,caption='Data table',klass='',totals=()):
    def render_rows(items):
        return ''.join('<tr>'+''.join('<td>'+str(z)+'</td>' for z in row)+'</tr>' for row in items)
    return (f'<div class="scroll {klass}" tabindex="0" role="region" aria-label="{esc(caption)}"><table><thead><tr>'
            +''.join('<th scope="col">'+h+'</th>' for h in heads)+'</tr></thead><tbody>'+render_rows(rows)
            +'</tbody>'+('<tfoot>'+render_rows(totals)+'</tfoot>' if totals else '')+'</table></div>')
def navlinks(active):
    menu=[('','Home'),('news','News'),('articles','Articles'),('prices','Prices'),('trade','Trade data'),('markets','Growing regions'),('products','Products'),('sources','Sources')]
    return ''.join('<a href="'+('/'+k+'/' if k else '/')+'"'+(' aria-current="page"' if k==active else '')+'>'+v+'</a>' for k,v in menu)
def regionlink(name):
    return f'<a href="/markets/{slug(name)}/">{name}</a>' if any(r[0]==name for r in regions) else esc(name)
brand='<a href="/" class="brand" aria-label="MEVERDI home"><img width="39" height="44" src="/assets/mark.svg" alt="">MEVERDI</a>'
ad=('<a class="ad" href="https://aranikco.com/products/" rel="sponsored" data-promo="aranik">'
    '<span class="ad-photos" aria-hidden="true">'
    '<img src="/assets/aranik-kernel.webp" width="192" height="192" loading="lazy" decoding="async" alt="">'
    '<img src="/assets/aranik-paste.webp" width="192" height="192" loading="lazy" decoding="async" alt=""></span>'
    '<span class="ad-copy"><span class="ad-label">'
    '<img src="/assets/aranik-mark.webp" width="72" height="96" decoding="async" alt="">'
    '<span class="adtag">Advertisement</span></span>'
    '<b>ARANIK · Pistachio kernels, paste &amp; cream</b>'
    '<span class="adbtn">View ARANIK products</span></span></a>')
def mast(active, *, advertise=True):
    return f"""<a class="skip" href="#main">Skip to content</a>
    <header class="header">
    <div class="utility wrap"><span>{ic('world')} International edition</span><!--masthead-date--><a href="/methodology/">Methodology</a><a href="/advertise/">Advertise</a></div>
    <div class="wrap mast">{brand}<span class="tagline">Pistachio news<br>&amp; market data</span>{ad if advertise else ''}<div class="mobiletools"><button class="openq" aria-label="Search">{ic('search')}</button><button id="toggle" aria-label="Menu" aria-expanded="false" aria-controls="nav">{ic('menu')}</button></div></div>
    <!--language-picker--><div class="navline"><div class="wrap navrow"><nav id="nav" aria-label="Sections">{navlinks(active)}</nav><button class="openq" aria-label="Search MEVERDI">{ic('search')} Search</button></div></div>
    </header>"""
# Selected dated observations, not a replicated or real-time price feed.
_USDA = 'https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/'
IT_CATANIA_REPORT = 'https://www.ismeamercati.it/ortofrutta/frutta-in-guscio'
IT_ROME_REPORT = 'https://agroalimroma.it/wp-content/uploads/2026/12/O.17.12.2026.pdf#page=5'
IT_FX_REPORT = 'https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261217.pdf'

def western_quotes():
    # Tuple: source, USD/kg, observation date, market/basis, grade, original unit/price.
    date_us, date_it = '2026-12-31', '2026-12-17'
    lb = Decimal('0.45359237')
    eur = Decimal('1.0711')
    return {
        'us': [
            (_USDA + '2293/2026-12-31/1374987/ams_2293_01708.pdf',
             f'${Decimal("143.75")/(25*lb):.2f}', date_us, 'Chicago wholesale · USDA',
             ('Roasted & salted · California',), '$143.75 / 25 lb'),
            (_USDA + '2288/2026-12-31/1374995/ams_2288_01712.pdf',
             f'${Decimal("225.00")/(24*lb):.2f}', date_us, 'Boston wholesale · USDA',
             ('California · 1-lb packs',), '$225.00 / 24 lb'),
        ],
        'it': [
            (IT_CATANIA_REPORT, f'${Decimal("14.00")*eur:.2f}', date_it, 'Origin quote · ISMEA',
             ('Catania · Grade 1',), '€14.00/kg'),
            (IT_ROME_REPORT, f'${Decimal("16.00")*eur:.2f}', date_it, 'Rome wholesale · CAR',
             ('California · 18–20',), '€16.00/kg'),
            (IT_ROME_REPORT, f'${Decimal("30.00")*eur:.2f}', date_it, 'Rome wholesale · CAR',
             ('California · Shelled',), '€30.00/kg'),
        ],
    }

def market_card(key, country, quote, visible=True):
    url, dollars, day, basis, grade, original = quote
    from .market_trends import series_for, sparkline
    product=' · '.join(f'<span>{esc(part)}</span>' for part in grade)
    currency, history = series_for(key, quote)
    trend = sparkline(history,currency)
    market_attr=f' data-market="{key}"' if visible else ''
    return (f'<a href="{esc(url)}"{market_attr}><span>{esc(country)}</span>'
            f'<span class="market-product">{product}</span><b><bdi>{esc(dollars)}</bdi> <small>USD/kg</small></b>{trend}'
            f'<small><time datetime="{esc(day)}"><bdi>{esc(day)}</bdi></time> · <span>{esc(basis)}</span></small>'
            + (f'<small><bdi>{esc(original)}</bdi></small>' if original else '') + '</a>')

def market_rotation():
    latest_date, fx_rate = max(IRAN_FX)
    iran = []
    for variety, form, size, raw in IRAN_ROWS:
        dollars = '$' + '–'.join(f'{Decimal(v.replace(",",""))/fx_rate:,.2f}' for v in raw.split('–'))
        grade = ('Dried unripe pistachios' if form == 'Kaldar' else variety, form, size)
        iran.append(('/prices/#iran', dollars, latest_date, IRAN_PRICE_BASIS, grade, ''))
    turkey = [('/prices/#nizip', f'${market_usd(mean,"TRY",nizip_fx_date(day)):,.2f}',
               day, 'Registered trade', (product, kind),
               f'ECB · {nizip_fx_date(day)}' if nizip_fx_date(day) != day else '')
              for (product,kind),(mean,day) in NIZIP_LATEST.items()]
    # Preserve the featured Boz HMS rate for browsers without JavaScript.
    turkey.insert(0,turkey.pop(next(i for i, row in enumerate(turkey) if row[4] == ('Boz kernel · grade 1','HMS'))))
    return {'ir':iran,'tr':turkey,**western_quotes()}

def tape():
    market_names=(('ir','Iran'),('tr','Türkiye'),('us','United States'),('it','Italy'))
    from .market_trends import series_for, source_links
    pools=market_rotation()
    # Stable, named benchmarks; do not rotate a kernel into an in-shell card.
    benchmarks={'ir':('Fandoghi','Open shell','28–30'),'tr':('Boz kavlak','HMS'),
                'us':('Roasted & salted · California',),'it':('Catania · Grade 1',)}
    cards=''.join(market_card(key,country,next(q for q in pools[key] if q[4]==benchmarks[key])) for key,country in market_names)
    return ('<section class="watch market-overview" aria-labelledby="market-heading"><div class="market-heading"><h2 class="watchtag" id="market-heading">'
            +ic('data')+' <span>Selected benchmarks by product</span></h2><a class="textlink" href="/prices/">All prices</a></div><p class="benchmark-note">Market prices are not like-for-like across different grades and markets.</p><div class="market-cards">'+cards+'</div>'
            +source_links()+'</section>')

def western_price_sections():
    from .market_trends import price_trend_cell
    sections=[]
    quotes=western_quotes()
    for key, country in [('us','United States'),('it','Italy')]:
        rows=[]
        for url,dollars,day,basis,grade,original in quotes[key]:
            product=' · '.join(f'<span>{esc(part)}</span>' for part in grade)
            market=(f'<a class="textlink" href="{esc(url)}">{esc(basis)}</a> · '
                    f'<time datetime="{esc(day)}"><bdi>{esc(day)}</bdi></time>')
            rows.append((product,market,highlighted_price(dollars.removeprefix('$'),esc(original)),price_trend_cell(key,(url,dollars,day,basis,grade,original))))
        fx=(f'<p class="details"><a class="textlink" href="{esc(IT_FX_REPORT)}">ECB · EUR/USD</a>'
            ' · <bdi>1 EUR = 1.0711 USD</bdi></p>' if key=='it' else '')
        sections.append(block(key,country,'Products and price bases differ by market.',
                              table(['Product','Market and date','Latest price per kg','Price change and history'],rows,country)+fx,''))
    return ''.join(sections)

def tail(home=False):
    newsletter = '<!--newsletter-home-->' if home else ''
    return f"""<footer><div class="wrap">{newsletter}
    <div class="footrow">{brand}<nav aria-label="Footer">{navlinks('none')}</nav></div>
    <div class="credits"><span>© 2026 MEVERDI</span><a href="{ABOUT_PATH}">{esc(ABOUT_COPY['en'][0])}</a><a href="/methodology/">Data &amp; editorial policy</a><a href="mailto:editor@meverdi.com">Corrections</a><a href="/advertise/">Advertise</a><a href="mailto:info@meverdi.com">info@meverdi.com</a></div>
    </div></footer>
    <dialog id="search" aria-label="Search MEVERDI"><div class="searchbar">{ic('search')}<input type="search" autofocus aria-label="Search stories and markets" placeholder="Search stories, markets and products"><button aria-label="Close search">{ic('close')}</button></div>
    <div class="qresults"></div></dialog>"""
index=[]
def make(url,heading,sub,body,section=None,labels='',kind='Section'):
    if section is None:section=url.strip('/').split('/')[0]
    data={'@context':'https://schema.org','@type':'NewsArticle' if kind=='News' else ('Article' if kind=='Article' else ('AboutPage' if url==ABOUT_PATH else 'WebPage')),'name':heading,'description':sub,'inLanguage':'en'}
    if kind in ['News','Article']:data.update(headline=heading,publisher={'@type':'Organization','name':'MEVERDI'},author={'@type':'Organization','name':'MEVERDI Editorial Team','url':'https://meverdi.com/about/'})
    if kind == 'News' and url.strip('/').split('/')[-1] == WEEKLY_SLUG:
        data['datePublished']='2026-12-26'
    if kind == 'News' and stories[url.strip('/').split('/')[-1]].get('publication_date'):
        data['datePublished']=stories[url.strip('/').split('/')[-1]]['publication_date']
    if kind == 'Article' and url.strip('/').split('/')[-1] in SERIES_SLUGS:
        data['datePublished'] = stories[url.strip('/').split('/')[-1]]['date']
    template=f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(heading)} | MEVERDI</title><meta name="description" content="{esc(sub)}"><meta property="og:site_name" content="MEVERDI">
<!--page-headers--><!--social-meta--><meta name="theme-color" content="#123e32">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml"><link rel="preload" href="/assets/Headline.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/press.css?v=turkey-compare-v1"><script type="application/ld+json">{json.dumps(data).replace('<',chr(92)+'u003c')}</script>
<script defer src="/assets/index.js?v=market-landing-v1"></script><script defer src="/assets/press.js?v=market-audit-v2"></script></head><body>
{mast(section, advertise=(url != ABOUT_PATH))}<main id="main" class="wrap{' home-edition' if url=='/' else ''}">{body}</main>{tail(url=='/')}</body></html>"""
    if url in pages: raise ValueError('Duplicate edition route '+url)
    pages[url]=template
    index.append([heading,url,kind,labels,sub])

HOME_TITLE = 'Pistachio news, prices and global trade'
HOME_INTRO = 'International coverage of pistachio orchards, prices, exports and food ingredients.'

def headline_area():
    from .market_trends import feature_markup
    lead=stories['spain-orchards']
    return f"""<section class="home-overview" aria-labelledby="home-heading">
      <div class="home-intro"><h1 id="home-heading">{HOME_TITLE}</h1><p>{HOME_INTRO}</p></div>
      <nav class="home-quick" aria-label="Quick access">
        <a href="/prices/">Prices</a><a href="/news/">Latest news</a><a href="/events/">Exhibition calendar</a><a class="newsletter-quick" href="#newsletter">Email updates</a>
      </nav>
    </section>
    {tape()}
    <!--newsletter-home-top-->
    <div class="home-board">
      <section id="latest" aria-labelledby="latest-heading">
        {section('Latest news','/news/','All news',id='latest-heading')}
        <!--published-updates-->
      </section>
      <section class="home-feature" id="top" aria-labelledby="feature-heading">
        {section('Featured story',id='feature-heading')}
        <a href="{path(lead)}" class="lead story">{pic('grove')}<div class="blurb">{meta(lead)}<h3>{esc(lead['title'])}</h3><p>{esc(lead['deck'])}</p></div></a>
        {feature_markup()}
      </section>
      <!--home-calendar-->
    </div>
    <div class="mobilead">{ad}</div>"""

def inline_ad(placement):
    return (f'<aside class="inline-ad" id="inline-ad-{placement}" aria-label="Advertisement">'
            '<a class="inline-ad-link" href="/advertise/">'
            '<span class="adtag">Advertisement</span><b>Reach pistachio buyers</b>'
            '<span class="inline-ad-cta">Advertise here</span></a></aside>')

def frontdata():
    tr=trade['imfull']; prev=trade['im24']
    country_profiles={name:region for name,region,*_ in regions}
    production_rows=sorted(
        ((name, stats['production']) for name,stats in HARVEST.items()
         if stats.get('production', (None,''))[0] is not None),
        key=lambda row: descending_weight(row[1][0], row[0]),
    )[:5]
    growing=[]
    for name,(weight,flag) in production_rows:
        region=country_profiles.get(name,EXTRA_REGIONS.get(name,''))
        href=f'/markets/{slug(name)}/' if name in country_profiles else f'/markets/#harvest-{slug(name)}'
        metric=f'<strong><bdi>{weight:,.0f}</bdi> t</strong>'
        if flag in ('E','I'):
            metric+='<span>FAO estimate</span>'
        elif flag == 'INC':
            metric+='<span>INC estimate</span>'
        growing.append(f'<a href="{href}"><div><b>{esc(name)}</b><span>{esc(region)}</span></div><div>{metric}</div></a>')
    import_markets=sorted((name for name,(_, weight) in tr.items()
                           if weight is not None and name not in ('World','European Union')),
                          key=lambda name: descending_weight(tr[name][1], name))[:5]
    rows=[]
    for name in import_markets:
        v,q=tr[name]
        rows.append([regionlink(name),f'{q/1000:,.2f} t',change(q,prev.get(name,(None,None))[1]),f'${v/1000:,.1f}m'])
    return f"""<div class="regiongrid sectiongap"><section id="home-growing-regions">{section('Growing regions','/markets/','All regions')}
    <p class="small">{YEAR} · <span>In-shell production</span></p>
    <div class="around">{''.join(growing)}</div>
    </section><section id="home-pistachio-imports">{section('Pistachio imports','/trade/','Full data')}
    <p class="small">2025 · Fresh or dried · Volume change from 2024</p>
    {table(['Reporter','Weight','YoY','USD'],rows,'Top reported imports by weight')}
    <p class="small"><a href="{esc(refs['imfull'][-1])}">World Bank WITS</a> · UN Comtrade · HS 080250 · <span>Reporting countries only</span></p></section></div>"""
def world_news(rows=None, limit=3):
    """Select the most recently published brief from each distinct country."""
    ranked = sorted(news if rows is None else rows,
                    key=lambda row: (row.get('publication_date', row['date']), row['date']),
                    reverse=True)
    selected, seen = [], set()
    for row in ranked:
        country = row['region']
        if country in seen or country in ('Global', 'World', 'European Union'):
            continue
        selected.append(row)
        seen.add(country)
        if len(selected) == limit:
            break
    return selected

def home():
    out=headline_area()+inline_ad('home')
    out+='<section class="sectiongap" id="features">'+section('Articles & analysis','/articles/','All articles')+'<div class="trio">'+''.join(card(a,'feature') for a in [stories[key] for key in SERIES_SLUGS[:3]])+'</div></section>'
    out+='<div class="directory"><a href="/products/">Pistachios &amp; derivatives</a>'+toolsbar([(esc(n),'/products/#'+slug(n)) for n,*_ in products])+'</div>'
    out+=frontdata()
    out+='<section class="sectiongap" id="world-news">'+section('Around the world','/news/','All news')+'<div class="trio">'+''.join(card(s,'feature') for s in world_news())+'</div></section>'
    make('/',HOME_TITLE,HOME_INTRO,out)
def line_filter(placeholder,options=None,secondary=None):
    return '<div class="filters"><label>'+ic('search')+f'<input type="search" data-query placeholder="{esc(placeholder)}" aria-label="{esc(placeholder)}"></label>'+('<select data-group aria-label="Filter by category">' + ''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v,t in options)+'</select>' if options else '')+('<select data-topic aria-label="Filter by topic">'+''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v,t in secondary)+'</select>' if secondary else '')+'<span role="status" data-count></span></div>'
ARTICLE_BUCKETS = {
    'organic-pistachios': 'Organic',
    'pistachio-coa': 'Quality',
    'paste-and-cream': 'Quality',
}

def archive_bucket(story):
    return SERIES_TOPICS.get(story['slug']) or ARTICLE_BUCKETS.get(story['slug'],'Market guides')

def archive(rows,kind):
    isn=kind=='news'
    out=title('Reporting' if isn else 'Research & analysis','Pistachio news' if isn else 'Articles & analysis','Browse news by source date or reporting period. Filter by market to follow a particular origin.' if isn else 'Read practical guides to crop cycles, trade data and the ingredients used by food manufacturers.')
    if isn:
        out+=toolsbar([('2027 exhibitions','/events/')])
    field = (lambda s: s['region']) if isn else archive_bucket
    tags=sorted({field(s) for s in rows})
    topics=[('','All topics')]+[(t,t) for t in sorted({s['topic'] for s in rows})] if isn else None
    opts=[('','All markets' if isn else 'All topics')]+[(t,t) for t in tags]
    out+='<!--published-updates--><section data-filterable>'+line_filter('Search '+kind,opts,topics)
    for s in rows:
        guide_attr=' data-buying-guide' if s['slug'] in BUYER_GUIDE_SOURCES else ''
        out+=f'<div data-item{guide_attr} data-key="{esc(field(s))}" data-topic-key="{esc(s["topic"])}" data-words="{esc(s["topic"])}">{card(s,"liststory",True)}</div>'
    out+='<p data-empty hidden>No results. Try a shorter search or choose another category.</p></section>'
    make('/'+kind+'/', 'News' if isn else 'Articles & analysis', 'Market news on harvests, price movements, exports and developments in the pistachio industry.' if isn else 'Practical guides and analysis on pistachio grades, quality, trade, safety and processing.',out)
def story_page(s):
    n=s['kind']=='news'
    related=sorted([x for x in NEWS+ARTICLES if x!=s and x['slug'] not in BUYER_GUIDE_SOURCES],key=lambda x:(x['region']!=s['region'],x['photo']==s['photo'],x['kind']==s['kind']))[:3]
    if s['slug'] in SERIES_SLUGS:
        peers = [stories[key] for key in SERIES_SLUGS if key != s['slug']]
        related = sorted(peers, key=lambda x: x['topic'] != s['topic'])[:3]
    body=''.join('<h2>'+esc(t[2:])+'</h2>' if t.startswith('# ') else '<p>'+esc(t)+'</p>' for t in s['copy'].splitlines() if t.strip())
    area=next((r for r in regions if r[0]==s["region"]),None)
    market=''
    if area:
        name,loc,_,metric,period,*_=area
        market=f'<a class="marketfact" href="/markets/{slug(name)}/"><span class="kicker">{name}</span><strong>{metric}</strong><span>{esc(period)}</span><span class="textlink">View {name} market data</span></a>'
    caption='MEVERDI editorial illustration' if s['slug'] in BUYER_GUIDE_SOURCES or s['slug'] in SERIES_SLUGS else 'Illustration generated for MEVERDI'
    if s['photo'] == 'weekly-nizip-w52':
        caption='MEVERDI editorial chart'
    if s['photo'] in EDITORIAL_PHOTOS:
        caption=photo_caption(s['photo'])
    cover = f'<figure>{pic(s["photo"],article=True)}<figcaption>{caption}</figcaption></figure>' if s['photo'] else ''
    block=f"""<div class="storypage"><article>
    <div class="crumb"><a href="/{s['kind']}/">{s['kind'].title()}</a> / {regionlink(s['region'])} / {esc(s['topic'])}</div>
    <h1>{esc(s['title'])}</h1><p class="deck">{esc(s['deck'])}</p>
    <div class="byline"><span><a href="/about/" rel="author">MEVERDI Editorial Team</a> &nbsp; · &nbsp; {s['date_kind']} &nbsp; <time datetime="{s['date']}">{date(s['date'])}</time></span><button class="copy">{ic('copy')} Copy link</button></div>
    {cover}
    <div class="prose">{body}</div>
    <div class="footnotes"><h2>Sources</h2>{cited(s["refs"])}</div></article>
    <aside>{section("Related reading")}{briefList(related)}{market}<a class="textlink" href="/trade/">Explore trade data</a></aside></div>"""
    make(path(s),s['title'],s['deck'],block,labels=s['topic']+' '+s['region'],kind='News' if n else 'Article')

mirror={'United States':'fromUSA','Spain':'fromESP','Italy':'fromITA','Greece':'fromGRC','Australia':'fromAUS','Türkiye':'fromTUR','Uzbekistan':'fromUZB','Iran':'wIran','Argentina':'aTrade','Syria':'syrtrade','Tunisia':'tuntrade','Afghanistan':'afgtrade'}
def unit(v,q):
    return f'{v*1000/q:,.2f}' if q else '—'
def tonnes(q):return f'{q/1000:,.2f}' if q is not None else '—'
def toolsbar(items):
    return '<div class="inpage">'+''.join(f'<a href="{link}">{label}</a>' for label,link in items)+'</div>'
def block(id,heading,intro,content,keys=''):
    return '<section class="datablock" id="'+id+'">'+section(heading)+'<p class="details">'+intro+'</p>'+content+(dataNote(keys) if keys else '')+'</section>'
# MEVERDI Gregorian reconstruction from IPA crop years 2023–25 and IRICA solar-period unit values.
# These are approximate figures, not WITS or original customs returns.
iran_calendar_estimate = [[2024,146000000,1280000000],[2025,137000000,1120000000]]
iran_calendar_yoy = -6.374
iran_calendar_usd_kg = 8.168
def customs_csv():
    filename='MEVERDI-pistachio-trade.csv'
    with StringIO(newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['Reporter','Direction','Partner','Year','HS 1988/92','Trade value USD','Weight kg','Unit value USD/kg','Data source'])
        for key,entries in trade.items():
            origin=next((n for n,k in mirror.items() if k==key),'World')
            for name,(v,q) in entries.items():
                writer.writerow([name,'Exports' if key.startswith('ex') else 'Imports',origin,2024 if key.endswith('24') else 2025,'080250',round(v*1000),q,round(v*1000/q,4) if q else None,refs[key][-1]])
        for year, kg, usd in iran_calendar_estimate:
            if 'Iran' in trade['ex24' if year == 2024 else 'exfull']:
                continue
            writer.writerow(['Iran','Exports','World',year,'080250',usd,kg,round(usd/kg,1),
                             'Calculated from IPA shipments and Iran Customs unit values; not an official annual return'])
        generated_assets[filename]=file.getvalue().encode('utf-8-sig')
    return f'<a href="/assets/{filename}" class="btn" download>Download customs data (CSV)</a>'
def descending_weight(weight, *tie_breakers):
    """For weight rankings, missing values follow all reported values."""
    return (weight is None, -(weight or 0), *tie_breakers)

def customs(direction):
    now=trade[direction+'full'];then=trade[direction+'24']
    countries = set(now) | set(then)
    iran_estimated = direction == 'ex' and 'Iran' not in countries
    (_, kg24, usd24), (_, kg25, usd25) = iran_calendar_estimate
    if iran_estimated:
        countries.add('Iran')
    def latest_weight(n):
        return kg25 if iran_estimated and n == 'Iran' else now.get(n, (None, None))[1]
    countries = sorted(countries, key=lambda n: descending_weight(latest_weight(n), n))
    matrix=[]
    for n in countries:
        if iran_estimated and n == 'Iran':
            matrix.append([
                '<a href="#iran-exports">Iran</a>',
                tonnes(kg24), tonnes(kg25), f'{iran_calendar_yoy:+.1f}%',
                f'{usd24/1000:,.0f}', f'{usd25/1000:,.0f}', f'{iran_calendar_usd_kg:.1f}',
            ])
        else:
            v,q=now.get(n,[None,None]);w,r=then.get(n,[None,None])
            matrix.append([regionlink(n),tonnes(r),tonnes(q),change(q,r),f'{w:,.2f}' if w else '—',f'{v:,.2f}' if v else '—',unit(v,q)])
    rendered = table(['Reporter','2024 t','2025 t','Weight YoY','2024 USD 000','2025 USD 000','2025 USD/kg'],matrix,'International trade')
    return rendered
def routes(selected=None):
    entries=[(origin,name,value,weight)
             for origin,k in mirror.items() if not selected or origin==selected
             for name,(value,weight) in trade[k].items()]
    entries.sort(key=lambda row: descending_weight(row[3], row[0], row[1]))
    rows=[[regionlink(origin),regionlink(name),tonnes(weight),f'{value:,.2f}',unit(value,weight)]
          for origin,name,value,weight in entries]
    if selected:
        return table(['Importer','Tonnes','USD 000','USD/kg'],[row[1:] for row in rows],'Imports by origin')
    return table(['Origin','Importer','Tonnes','USD 000','USD/kg'],rows,'Imports by origin')
def route_finder():
    countries=[('','All origins')]+[(x,x) for x in sorted(mirror)]
    return '<div data-filterable data-pairs>'+line_filter('Search origin or importer',countries)+routes()+'<p data-empty hidden>No matching route in this selection.</p></div>'
def comparison(data,what,a,b,rank_weight=False):
    def row(k,x,y):
        return [k,f'{x:,.2f}' if data is not crop else f'{x:,}',
                f'{y:,.2f}' if data is not crop else f'{y:,}',change(y,x)]
    rows, summary = list(data), []
    if rank_weight:
        summary = [r for r in rows if r[0] in ('Total exports', 'World')]
        rows = sorted((r for r in rows if r[0] not in ('Total exports','World')),
                      key=lambda r: descending_weight(r[2],r[0]))
    return table([what,a,b,'Change'],[row(*r) for r in rows],what+' comparison',
                 'total' if data is not shipments else '',totals=[row(*r) for r in summary])
def iran_export_panel():
    # IPA crop years begin in Mehr. Product weights sum the five reported shipment forms.
    reported = [
        ('1404/10', 10092, 13531), ('1404/11', 13273, 18481), ('1404/12', 6935, 8756),
        ('1405/01', 5364, 6866), ('1405/02', 7033, 9132), ('1405/03', 4339, 6438),
        ('1405/04', 3600, 5307), ('1405/05', 5383, 7275), ('1405/06', 6702, 9220),
        ('1405/07', 10653, 12794), ('1405/08', 12979, 15255),
    ]
    # 2022–2025 crop seasons: month 3 divided by the first two months' total.
    ratios = sorted(a/b for a,b in [(10031,16508), (15624,30400), (25061,57712), (16019,45459)])
    base_eq = sum(row[2] for row in reported[-2:])
    product_share = sum(row[1] for row in reported[-2:]) / base_eq
    scenario_eq = [base_eq * ratio * 28/30 for ratio in [ratios[0], (ratios[1]+ratios[2])/2, ratios[-1]]]
    scenario_net = [eq * product_share for eq in scenario_eq]
    def rounded_estimate(value):
        return f'{round(value,-2):,.0f}'
    def interval(low, high):
        return f'{round(low,-2):,.0f}–{round(high,-2):,.0f}'
    observations = [(net,[f'<bdi>{period}</bdi>', f'{net:,}', f'{eq:,}', 'Reported (IPA)'])
                    for period,net,eq in reported]
    observations.append((scenario_net[1],['1405/09 · through day 28', rounded_estimate(scenario_net[1]),
                                          rounded_estimate(scenario_eq[1]), '<strong>Estimated</strong>']))
    data = [row for _,row in sorted(observations,key=lambda item: descending_weight(item[0]))]
    net_total, eq_total = (sum(row[i] for row in reported) for i in [1,2])
    totals = [
        ['Total · 11 reported months', f'{net_total:,}', f'{eq_total:,}', 'Reported (IPA)'],
        ['Total · including estimate', rounded_estimate(net_total+scenario_net[1]), rounded_estimate(eq_total+scenario_eq[1]), 'Estimated'],
    ]
    monthly = table(['Period (Solar Hijri)', 'Net weight (t)', 'In-shell equivalent (t)', 'Status'],
                    data,'Monthly shipments and estimate','total',totals=totals)
    sensitivity = table(['Period (Solar Hijri)', 'Net weight (t)', 'In-shell equivalent (t)'],
                        [['Azar 1405 estimate through day 28', interval(scenario_net[0], scenario_net[-1]), interval(scenario_eq[0], scenario_eq[-1])]],
                        'Azar 1405 estimate through day 28')
    links = ('<p class="details"><a href="https://www.iranpistachio.org/en/images/stat/2025/annual_report12_2025.pdf">'
             'IPA: 2025 crop annual report</a> · '
             '<a href="https://www.iranpistachio.org/en/images/stat/2026/annual_report2_2026.pdf">'
             'IPA: 2026 crop annual report</a></p>')
    return '<span id="iran-exports" aria-hidden="true"></span>' + block(
                 'iran-monthly-shipments', 'Monthly shipments and estimate',
                 "From Dey 1404 to 28 Azar 1405 (19 December 2026). Reported months are from the Iran Pistachio Association (IPA), based on Iranian customs. Net weights are sums of the reported product forms, rounded in the source; in-shell equivalent is a separate measure.",
                 monthly + '<p class="details">MEVERDI applies the median historical ratio of Azar shipments to total Mehr and Aban shipments (2022–2025 crops) to the current season, prorated by 28/30 days. Net weight uses the latest two months’ product mix. The range uses the lowest and highest historical ratios; it is not a confidence interval. There is no verified monthly dollar series here.</p>' + sensitivity + links)

def trade_page():
    out=title('Data centre','Pistachio trade','Compare two years of customs returns, follow US monthly shipments and check the global harvest balance. All weights are metric.')
    out+='<nav class="trade-shortcuts" aria-label="Trade overview"><a href="#exports">Exports</a><a href="#imports">Imports</a></nav>'
    out+=toolsbar([('Iran exports','#iran-exports'),('By origin','#partners'),('US shipments','#shipments'),('Production','#crop')])
    out+='<div class="callout"><p>Annual tables use HS 080250 for fresh or dried pistachios, including both shells and kernels. USD/kg is a customs unit value. A dash indicates missing data. Swipe wide tables to see all columns.</p>'+customs_csv()+'</div>'
    out+='<div data-filterable data-tables>'+line_filter('Filter annual trade by reporter')
    for d,k in [('Imports','im'),('Exports','ex')]:
        out+=block(d.lower(),d+' by country','Selected reporters · All trading partners · Value in thousands of US dollars',customs(k),(k+'full '+k+'24') if k=='im' else '')
    out+='<p data-empty hidden>No matching reporter. Check the selected bilateral routes below.</p></div>'
    out+=iran_export_panel()
    out+=block('partners','Imports by origin · 2025','Selected routes as reported by the importing country. These figures overlap with national totals and cover only selected destinations. Import and export reports can differ because of valuation, timing and transit.',route_finder(),' '.join(mirror.values()))
    out+=block('shipments','US export shipments','November 2026 compared with the same month a year earlier. The Administrative Committee for Pistachios tracks handler shipments. The total covers all destinations.',comparison(forms,'Product form','Nov 2025 t','Nov 2026 t',rank_weight=True)+'<h3>Selected destinations</h3>'+comparison(shipments,'Destination','Nov 2025 t','Nov 2026 t',rank_weight=True),'nov novlb cali')
    out+=block('crop','Pistachio production','In-shell tonnes by marketing year, USDA’s October 2026 assessment. The EU aggregate includes Spain, Italy and Greece.',comparison(crop,'Market','2024/25 t','2025/26 t',rank_weight=True),'usdanew')
    make('/trade/','Pistachio trade and production','Annual imports and exports, selected bilateral flows and monthly shipment data.',out,labels="Comtrade customs WITS origin shipments production volume")
def compare_panel(name):
    parts=[]
    for d,label in [('im','Imports'),('ex','Exports')]:
        val1=trade[d+'24'].get(name,[0,None])[1]
        val2=trade[d+'full'].get(name,[0,None])[1]
        if not val1 or not val2:continue
        group=f'<div class="bardata"><h3>{label} by weight {change(val2,val1)}</h3>'
        for year,v in [(2024,val1),(2025,val2)]:
            pct=100*v/max(val1,val2)
            group+=f'<div><span>{year}</span><i aria-hidden="true" style="--v:{pct:.5f}%"></i><b>{tonnes(v)} t</b></div>'
        parts.append(group+'</div>')
    if not parts:return ''
    note='<p class="small">Each chart uses its own scale. Percentages show the annual change in tonnes.</p>' if len(parts)>1 else ''
    return '<div class="compare">'+''.join(parts)+'</div>'+note
def harvest_stats(name):
    pair = HARVEST.get(name, {})
    out = '<dl class="harvest-stats">'
    for key, label, unit in (('area','Area harvested','ha'), ('production','In-shell production','t')):
        obs = pair.get(key)
        if obs is None:
            value = '<span class="harvest-missing">Not reported</span>'
        else:
            amount, flag = obs
            value = f'<strong><bdi>{amount:,.0f}</bdi> <small>{unit}</small></strong>'
            if flag in ('E', 'I'):
                value += '<small class="harvest-flag">FAO estimate</small>'
            elif flag == 'INC':
                value += '<small class="harvest-flag">INC estimate</small>'
        out += f'<div><dt>{label}</dt><dd>{value}</dd></div>'
    return out + '</dl>'

def italy_bronte_panel():
    c = MARKET_COPY
    links = '<ul class="citations">' + ''.join(
        f'<li><a class="cite" href="{esc(url)}" rel="noopener noreferrer">{esc(c[key])}</a></li>'
        for key, url in BRONTE_SOURCES.items()
    ) + '</ul>'
    body = ''.join(
        f'<h3>{esc(c[key + "_title"])}</h3><p>{esc(c[key + "_text"])}</p>'
        for key in ('sicily', 'market')
    )
    return block('bronte', esc(c['bronte_title']), esc(c['bronte_text']), body + links
                 + toolsbar([(esc(c['italy_quotes']), '/prices/#it'),
                             (esc(c['italy_news']), '/news/sicily-origin/')]))


def markets():
    out=title(str(YEAR),'Growing regions',esc(HARVEST_INTRO))
    cards = [(name, area, True) for name, _, area, *_ in regions] + [
        (name, area, False) for name, area in EXTRA_REGIONS.items() if name in HARVEST
    ]
    continents = sorted({area for _, area, _ in cards})
    options = [('','All continents')] + [(x,x) for x in continents]
    filters = line_filter('Find a region or country',options)
    rank = ('<select data-harvest-sort aria-label="Sort countries">'
            '<option value="production">Sort by production</option>'
            '<option value="area">Sort by harvested area</option></select>')
    out+='<section data-filterable class="harvest-index">'+filters.replace('<span role="status"',rank+'<span role="status"',1)
    out+=f'<p class="details">{esc(HARVEST_NOTE)}</p><p class="details"><a class="textlink" href="{HARVEST_SOURCE}">FAOSTAT · Crops and livestock products</a>'
    out+=''.join(f' · <a class="textlink" href="{esc(url)}">{esc(label)}</a>' for label,url in SUPPLEMENTARY_SOURCES.items())
    out+='</p><div class="marketgrid" data-harvest-grid>'
    aliases={'Spain':'andalucia andalucía jaen jaén kerman southern spain','Türkiye':'turkey gaziantep nizip','United States':'usa america california','Italy':'sicilia etna bronte raffadali'}
    locs = {row[0]:row[1] for row in regions}
    def amount(name, key):
        return HARVEST.get(name, {}).get(key, (-1, ''))[0]
    for name, area, has_profile in sorted(cards, key=lambda row: (-amount(row[0],'production'), row[0])):
        key=slug(name)
        tag='a' if has_profile else 'article'
        href=f' href="/markets/{key}/"' if has_profile else ''
        extra=aliases.get(name,'') + ' ' + locs.get(name,'')
        out+=(f'<{tag}{href} class="harvest-card" id="harvest-{key}" data-item data-key="{esc(area)}" data-words="{esc(name+" "+extra)}" '
              f'data-area="{amount(name,"area")}" data-production="{amount(name,"production")}">'
              f'<span class="kicker">{esc(area)}</span><h2>{esc(name)}</h2>{harvest_stats(name)}</{tag}>')
    for name,loc,area,metric,period,r,paragraph,r2,related in regions:
        key=slug(name)
        heading, summary = (MARKET_COPY['italy_title'], MARKET_COPY['italy_deck']) if key=='italy' else (name, loc)
        if key=='iran':
            from .iran_profile import TITLE, DESC
            heading, summary=TITLE,DESC
        country=title(f'<a href="/markets/">Growing regions</a> &nbsp; / &nbsp; <span>{esc(area)}</span>',esc(heading),esc(summary))
        if key=='italy':
            country+=italy_bronte_panel()
        if key=='iran':
            from .iran_profile import markup
            country+=markup()
        country+=f'<div class="report"><div><strong>{metric}</strong><span>{esc(period)}</span></div><p>{esc(paragraph)}</p></div>'+dataNote(' '.join(dict.fromkeys([r,r2])))
        rows=[];ks=[]
        for label,k in [('Imports','im'),('Exports','ex')]:
            for year,suffix in [(2025,'full'),(2024,'24')]:
                ref=k+suffix
                if name in trade[ref]:
                    v,q=trade[ref][name];ks.append(ref)
                    rows.append([label,year,tonnes(q),f'{v:,.2f}',unit(v,q)])
        if rows:country+=block('customs','National customs data','Fresh or dried pistachios · HS 080250 · World partners. Unit values are averages for the reported mix. A dash indicates an unavailable weight.',compare_panel(name)+table(['Flow','Year','Tonnes','USD 000','USD/kg'],rows,'National trade'),' '.join(ks))
        supplier_rows=[[regionlink(other),tonnes(q),f'{v:,.2f}',unit(v,q)] for other,(v,q) in sorted(((o,trade[k][name]) for o,k in mirror.items() if name in trade[k]),key=lambda pair:-pair[1][0])]
        if supplier_rows:
            country+=block('supplier','Selected origins · 2025','Pistachios imported into '+name+' from selected growing countries. These figures are part of the national import total.',table(['Origin','Tonnes','USD 000','USD/kg'],supplier_rows,'Imports by producing country'),' '.join(k for k in mirror.values() if name in trade[k]))
        if name in mirror:country+=block('routes','Selected importers · 2025','Imports from '+name+' reported by the destinations listed below.',routes(name),mirror[name])
        if name in ('United States','Spain','Italy','Greece','Türkiye','Australia','Argentina'):
            check=forms if name=='United States' else [entry for entry in shipments if entry[0]==name]
            country+=block('shipments','US export shipments','Monthly physical shipments as reported by US handlers.',comparison(check,'Product form' if name=='United States' else 'Destination','Nov 2025 t','Nov 2026 t'),'nov')
        actions=[('Global trade','/trade/'),('All regions','/markets/')]
        if name in ('Spain','Türkiye','Greece','Iran'):actions.insert(0,('Local prices','/prices/#'+('nizip' if name=='Türkiye' else key)))
        country+=toolsbar(actions)
        relateds=[stories[related]]+[s for s in news+ARTICLES if s['region']==name and s['slug']!=related]
        country+='<section class="sectiongap">'+section('Related coverage')+''.join(card(s,'liststory',True) for s in relateds)+'</section>'
        make('/markets/'+key+'/',heading,summary,country,labels=aliases.get(name,'')+' '+area,kind='Growing region')
    out+='</div><p data-empty hidden>No matching country. Try another region or continent.</p></section>'
    make('/markets/','Growing regions',HARVEST_INTRO,out,labels='FAOSTAT harvested area hectares production tonnes orchards pistachio')


IRAN_ROWS = [['Fandoghi', 'Open shell', '28–30', '3,740,000'], ['Fandoghi', 'Open shell', '30–32', '3,696,000'], ['Fandoghi', 'Open shell', '32–34', '3,685,000'], ['Fandoghi', 'Closed shell', '30–32', '3,382,500'], ['Akbari', 'Open shell', '20–22', '4,070,000'], ['Akbari', 'Open shell', '22–24', '3,932,500'], ['Akbari', 'Closed shell', '20–22', '3,547,500'], ['Akbari', 'Closed shell', '22–24', '3,492,500'], ['Ahmad Aghaei', 'Open shell', '24–26', '3,822,500'], ['Ahmad Aghaei', 'Open shell', '26–28', '3,753,750'], ['Ahmad Aghaei', 'Closed shell', '24–26', '3,492,500'], ['Ahmad Aghaei', 'Closed shell', '26–28', '3,437,500'], ['Kaleh Ghouchi', 'Open shell', '22–24', '3,808,750'], ['Kaleh Ghouchi', 'Open shell', '24–26', '3,740,000'], ['Kaleh Ghouchi', 'Closed shell', '22–24', '3,437,500'], ['Dried unripe pistachios', 'Kaldar', '10–20%', '7,590,000'], ['Dried unripe pistachios', 'Kaldar', '20–30%', '7,260,000'], ['Dried unripe pistachios', 'Kaldar', '30–40%', '6,985,000']]
IRAN_PRICE_BASIS = "Indicative selling rate"

IRAN_FX = [('2026-12-13', 288500), ('2026-12-14', 285200), ('2026-12-15', 285500), ('2026-12-16', 287500), ('2026-12-20', 289710), ('2026-12-26', 287900)]
IRAN_FX_SOURCE_URLS = {'2026-12-20': 'https://www.tgju.org/news/4046778', '2026-12-26': 'https://www.tgju.org/profile/price_dollar_rl'}  # Same-day bulletin, not a close.

SPAIN_OBSERVATION_DATE = '2026-12-13'
GREECE_OBSERVATION_DATE = '2026-12-04'
SPAIN_QUOTES = [['Reus','Kerman grano 20/22','5.60'],['Albacete','Kerman grano 20/22','9.50']]

GREECE_QUOTES = [['Open shell','Reported agreement','11.30'],['Closed shell','Reported agreement','10.60']]

EN_PRICE_COPY = {
    'headings': ('Product', 'Type, market or grade', 'Latest price per kg'),
    'titles': ('Türkiye · Nizip', 'Spain · Reus and Albacete', 'Greece · Thessaly', 'Iran · Domestic selling rates'),
    'notes': (
        MARKET_COPY['nizip_note'],
        'Week ending 13 December 2026 · Spanish agriculture ministry quotations. No traded volume was reported.',
        '4 December 2026 · Reported agreement of a growers’ cooperative, not a Greek market average.',
        'Indicative selling rate: mean of two announced purchase lists plus 10%; Fandoghi 32–34 uses one list plus 10%.',
    ),
    'toman': 'toman', 'fx': 'Domestic rates, not export prices. USD equivalents use the TGJU free-market quote on 26 December at 13:25 Tehran time (intraday, not closing), converted from rials to toman.',
    'dried': 'Dried unripe pistachios', 'open': 'Open shell', 'closed': 'Closed shell',
}

# ECB reference rates expressed as currency units per EUR. The Spanish
# weekly quote ends on a Sunday, so use the last preceding ECB fixing.
ECB_EURO_RATES = {
    '2026-12-04': {'USD': Decimal('1.0801')},
    '2026-12-11': {'USD': Decimal('1.0820'), 'TRY': Decimal('55.4064'), 'CNY': Decimal('7.2284')},
    '2026-12-18': {'USD': Decimal('1.0704'), 'TRY': Decimal('55.0372'), 'CNY': Decimal('7.1757')},
    '2026-12-21': {'USD': Decimal('1.0707'), 'TRY': Decimal('55.0748'), 'CNY': Decimal('7.1782')},
    '2026-12-22': {'USD': Decimal('1.0690'), 'TRY': Decimal('55.0132'), 'CNY': Decimal('7.1692')},
    '2026-12-23': {'USD': Decimal('1.0678'), 'TRY': Decimal('54.9524'), 'CNY': Decimal('7.1575')},
    '2026-12-24': {'USD': Decimal('1.0695'), 'TRY': Decimal('55.1905'), 'CNY': Decimal('7.1433')},
    '2026-12-28': {'USD': Decimal('1.0677'), 'TRY': Decimal('55.1446'), 'CNY': Decimal('7.1355')},
    '2026-12-29': {'USD': Decimal('1.0662'), 'TRY': Decimal('55.0983'), 'CNY': Decimal('7.1143')},
    '2026-12-30': {'USD': Decimal('1.0597'), 'TRY': Decimal('54.7889'), 'CNY': Decimal('7.0598')},
    '2026-12-31': {'USD': Decimal('1.0585'), 'TRY': Decimal('54.8701'), 'CNY': Decimal('7.0565')},

}
ECB_USD_SERIES = 'https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html'
ECB_TRY_SERIES = 'https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-try.en.html'
ECB_MARKET_FIXING = {'nizip': '2026-12-24', 'spain': '2026-12-11', 'greece': '2026-12-04'}

def market_usd(amount, currency, fixing_date):
    rates = ECB_EURO_RATES[fixing_date]
    per_euro = rates[currency] if currency != 'EUR' else Decimal('1')
    return Decimal(str(amount)) * rates['USD'] / per_euro

def highlighted_price(usd, local):
    return (f'<strong class="price-usd"><bdi>≈ ${usd} USD</bdi></strong>'
            f'<small class="price-local"><bdi>{local}</bdi></small>')

def price_with_usd(amount, currency, fixing_date):
    sign = '€' if currency == 'EUR' else '₺'
    local = f'{sign}{Decimal(str(amount)):,.2f}'
    return highlighted_price(f'{market_usd(amount, currency, fixing_date):,.2f}', local)

def ecb_fx_note(fixing_date, include_try=False):
    rates = ECB_EURO_RATES[fixing_date]
    usd_source = (f"https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/{fixing_date.replace('-', '')}.pdf"
                  if fixing_date in ('2026-12-04', '2026-12-11') else ECB_USD_SERIES)
    usd_link = f'<a class="textlink" href="{usd_source}">ECB · EUR/USD</a>'
    fx = f'1 EUR = {rates["USD"]:.4f} USD'
    if include_try:
        usd_link += f' · <a class="textlink" href="{ECB_TRY_SERIES}">EUR/TRY</a>'
        fx += f' = {rates["TRY"]:.4f} TRY'
    return (f'<p class="details">{usd_link} · '
            f'<time datetime="{fixing_date}"><bdi>{fixing_date}</bdi></time> · <bdi>{fx}</bdi></p>')

# Latest *distinct* grade and sale-type observations; do not relabel historic rows.
NIZIP_LATEST = {(product,kind):(str(mean),'2026-12-18') for product,kind,_,_,mean,_,_ in session}
NIZIP_HISTORY = {(product,kind): [('2026-12-18',str(mean))] for product,kind,_,_,mean,_,_ in session}
for day, rows in (
    ('2026-12-21', [
        ('Boz kavlak','HMS','655.76'), ('Boz kavlak','HTS','681.50'),
        ('Boz kavlak · grade 2','HMS','605.28'), ('Kırmızı kabuklu','HMS','579.14'),
        ('Kırmızı kabuklu','HTS','578.49'), ('Meverdi kavlak','HMS','603.00'),
        ('Siirt kırmızı kabuklu','HMS','680.00')]),
    ('2026-12-22', [
        ('Boz kavlak','HMS','676.55'), ('Roasted in-shell','HTS','1100.00'),
        ('Boz kernel','HMS','1703.98'), ('Boz kernel','HTS','1900.00'),
        ('Boz kernel · grade 1','HMS','1900.00'), ('Boz kernel · grade 1','HTS','2108.93'),
        ('Kırmızı kernel · grade 2','HMS','1490.00'), ('Meverdi kernel','HTS','1688.46')]),
    ('2026-12-23', [
        ('Boz kavlak','HMS','681.26'), ('Roasted in-shell','HTS','870.00'),
        ('Kırmızı kavlak','HMS','754.82'), ('Boz kernel','HTS','1800.00'),
        ('Boz kernel · grade 1','HMS','2000.01'), ('Kırmızı kernel','HMS','1557.00'),
        ('Siirt roasted in-shell','HTS','975.00')]),
    ('2026-12-24', [
        ('Boz kavlak','HMS','650.50'), ('Kırmızı kabuklu','HMS','690.00'),
        ('Boz kernel','HMS','1836.08'), ('Boz kernel · grade 1','HMS','1976.99'),
        ('Kırmızı kernel','HMS','1535.82')]),
    ('2026-12-25', [
        ('Boz kavlak','HMS','674.15'), ('Kırmızı kabuklu','HMS','621.37'),
        ('Kırmızı kabuklu · grade 2','HMS','495.00'), ('Boz kernel','HMS','1885.86'),
        ('Boz kernel · grade 2','HMS','1642.00'),
        ('Kırmızı kavlak','HMS','650.00'), ('Siirt kırmızı kabuklu','HMS','630.00')]),
    ('2026-12-28', [('Boz kavlak', 'HMS', '644.87'), ('Boz kavlak · grade 2', 'HMS', '580.00'), ('Roasted in-shell', 'HMS', '926.97'), ('Kırmızı kabuklu', 'HMS', '636.25'), ('Kırmızı kavlak', 'HMS', '620.18'), ('Boz kernel', 'HMS', '1768.36'), ('Boz kernel · grade 1', 'HMS', '1948.73'), ('Boz kernel · grade 2', 'HMS', '1450.00'), ('Kırmızı kernel', 'HMS', '1342.71'), ('Meverdi kernel', 'HMS', '1470.00'), ('Siirt Boz kavlak', 'HMS', '740.84'), ('Siirt kavlak', 'HMS', '733.00')]),
    ('2026-12-29', [('Boz kavlak', 'HMS', '654.46'), ('Boz kavlak', 'HTS', '575.00'), ('Roasted in-shell', 'HTS', '920.07'), ('Kırmızı kabuklu', 'HMS', '514.97'), ('Boz kernel', 'HTS', '1750.00'), ('Boz kernel · grade 1', 'HTS', '1989.51'), ('Roasted red kernel', 'HTS', '1589.18'), ('Kırmızı kernel', 'HTS', '1455.44'), ('Meverdi kernel', 'HTS', '1665.00')]),
    ('2026-12-30', [('Ana Çıtlak roasted in-shell', 'HTS', '1100.00'), ('Boz kavlak', 'HMS', '636.41'), ('Boz kavlak · grade 2', 'HMS', '551.85'), ('Boz kavlak · grade 2', 'HTS', '550.00'), ('Çıtlak kavlak', 'HMS', '900.00'), ('Kırmızı kavlak', 'HMS', '775.00'), ('Boz kernel', 'HMS', '1670.10'), ('Roasted red kernel', 'HTS', '1800.00')]),
    ('2026-12-31', [('Boz kavlak', 'HMS', '741.81'), ('Kırmızı kabuklu', 'HMS', '693.84'), ('Boz kernel · grade 1', 'HMS', '1993.71'), ('Meverdi kernel', 'HMS', '1570.39'), ('Siirt Boz kavlak', 'HMS', '1229.96')]),
):
    for product,kind,mean in rows:
        NIZIP_LATEST[(product,kind)] = (mean,day)
        NIZIP_HISTORY.setdefault((product,kind), []).append((day,mean))

# ECB does not publish on Christmas Day. Retain the trade date separately.
NIZIP_FX_OVERRIDES = {'2026-12-25': '2026-12-24', '2026-12-28': '2026-12-24', '2026-12-30': '2026-12-29'}

def nizip_fx_date(day):
    return NIZIP_FX_OVERRIDES.get(day, day)

def nizip_observation_date():
    return max(day for mean,day in NIZIP_LATEST.values())

refs['nizlatest'] = ['Nizip Commodity Exchange','Daily bulletin; 30 Dec update 14:05 Türkiye time; 28 and 29 Dec rechecked','Through 30 Dec 2026','https://niziptb.org.tr/tr/fiyat-bulteni?tur=gunluk']


def latest_price_sections(copy=None, varieties=None, nizip_products=None, *, keys=None):
    """Render one latest rate per grade/basis using the same table in every locale."""
    from .market_trends import price_trend_cell
    copy = EN_PRICE_COPY if copy is None else copy
    varieties = varieties or {}
    latest_date, fx_rate = max(IRAN_FX, key=lambda item: item[0])
    iran = []
    for variety, form, size, raw in IRAN_ROWS:
        name = copy['dried'] if form == 'Kaldar' else varieties.get(variety, variety)
        basis = 'Kaldar' if form == 'Kaldar' else copy['open' if form == 'Open shell' else 'closed']
        bounds = [int(value.replace(',', '')) for value in raw.split('–')]
        precision = 3 if max(bounds) < fx_rate else 2
        dollars = '–'.join(f'{value/fx_rate:.{precision}f}' for value in bounds)
        amount = highlighted_price(dollars, f'{esc(raw)} {esc(copy["toman"])}')
        grade=('Dried unripe pistachios' if form=='Kaldar' else variety,form,size)
        trend=price_trend_cell('ir',('/prices/#iran','',latest_date,IRAN_PRICE_BASIS,grade,''))
        iran.append((esc(name), f'{esc(basis)} · <bdi>{esc(size)}</bdi>', amount,trend))
    labels = nizip_products or {}
    tr = [(esc(labels.get(product,product)), f'{esc(kind)} · <time datetime="{day}"><bdi>{day}</bdi></time>'
           + (f' · ECB <time datetime="{nizip_fx_date(day)}"><bdi>{nizip_fx_date(day)}</bdi></time>'
              if nizip_fx_date(day) != day else ''),
           price_with_usd(mean, 'TRY', nizip_fx_date(day)),price_trend_cell('tr',('/prices/#nizip','',day,'Registered trade',(product,kind),'')))
          for (product,kind),(mean,day) in NIZIP_LATEST.items()]
    missing='<small class="trend-missing">No comparable previous quote</small>'
    es = [(esc(product), esc(market), price_with_usd(amount, 'EUR', ECB_MARKET_FIXING['spain']),missing)
          for market, product, amount in SPAIN_QUOTES]
    gr = [(esc(copy['open' if kind == 'Open shell' else 'closed']), '—', price_with_usd(amount, 'EUR', ECB_MARKET_FIXING['greece']),missing)
          for kind, _, amount in GREECE_QUOTES]
    fx_url = IRAN_FX_SOURCE_URLS.get(latest_date, 'https://www.tgju.org/profile/price_dollar_rl/history')
    fx_text = f'<p class="details">{esc(copy["fx"])} <a class="textlink" href="{esc(fx_url)}">TGJU</a> · <bdi>1 USD = {fx_rate:,} {esc(copy["toman"])}</bdi></p>'
    sections = []
    for i, (key, rows, source) in enumerate((
        ('nizip', tr, 'nizlatest'), ('spain', es, 'weekly50'), ('greece', gr, 'greeceDec'), ('iran', iran, ''),
    )):
        heading = esc(copy['titles'][i])
        note = esc(copy['notes'][i])
        if keys is not None and key not in keys:
            continue
        if key in ('iran', 'nizip'):
            observed = latest_date if key == 'iran' else nizip_observation_date()
            note = f'<time datetime="{observed}"><bdi>{observed}</bdi></time> · ' + note
        local_fx = fx_text if key == 'iran' else ecb_fx_note(ECB_MARKET_FIXING[key], include_try=key == 'nizip')
        if key == 'nizip':
            local_fx = '<details class="fx-details"><summary>Exchange rates by fixing date</summary>'+''.join(ecb_fx_note(day, include_try=True) for day in sorted({nizip_fx_date(day) for _,day in NIZIP_LATEST.values()}, reverse=True))+'</details>'
        details = ''
        if keys is None and key in PRICE_PATHS:
            details = f'<p class="details"><a class="textlink" href="{PRICE_PATHS[key]}">{esc(MARKET_COPY[key + "_link"])}</a></p>'
        sections.append(block(key, heading, note,
                              table([esc(h) for h in copy['headings']]+['Price change and history'], rows, copy['titles'][i]) + local_fx + details, source))
    return ''.join(sections)

# Daily published range from Shuangfu's own market bulletin (开心果, 公斤).
CHINA_HISTORY = [('2026-12-25', '81', '83', 'https://www.sfgjnm.com/'), ('2026-12-28', '82', '83', 'https://www.sfgjnm.com/'), ('2026-12-29', '81', '83', 'https://www.sfgjnm.com/'), ('2026-12-30', '80', '82', 'https://www.sfgjnm.com/')]
CHINA_QUOTE = ('2026-12-31', '80', '81', 'https://www.sfgjnm.com/')
CHINA_FIXING = '2026-12-31'

def china_price_section():
    day, low, high, url = CHINA_QUOTE
    fixing = CHINA_FIXING
    factors = ECB_EURO_RATES[fixing]
    bounds = [Decimal(x) for x in (low, high)]
    usd = '–'.join(f'{market_usd(value,"CNY",fixing):,.2f}' for value in bounds)
    cny = '–'.join(f'{value:g}' for value in bounds)
    market=(f'<a class="textlink" href="{esc(url)}">Shuangfu wholesale market · Chongqing</a> · '
            f'<time datetime="{esc(day)}"><bdi>{esc(day)}</bdi></time>')
    fx=(f'<p class="details">{ecb_reference("CNY")} · '
        f'<time datetime="{esc(fixing)}"><bdi>{esc(fixing)}</bdi></time> · '
        f'<bdi>1 EUR = {factors["USD"]:.4f} USD = {factors["CNY"]:.4f} CNY</bdi></p>')
    return block('cn','China','Local wholesale quotation, not a national average.',
                 table(['Product','Market and date','Latest price per kg','Price change and history'],
                       [('Pistachios · grade and origin not specified', market,
                         highlighted_price(usd, f'{cny} CNY/kg'),'<small class="trend-missing">No comparable previous quote</small>')],'China')+fx)

def ecb_reference(currency):
    ccy=esc(currency)
    return ('<a class="textlink" href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/'
            f'euro_reference_exchange_rates/html/eurofxref-graph-{ccy.lower()}.en.html">ECB · EUR/{ccy}</a>')

def price_landing_pages():
    for key, url in PRICE_PATHS.items():
        c = MARKET_COPY
        heading, desc = c[key+'_title'], c[key+'_deck']
        out = title('Market watch', esc(heading), esc(desc))
        guide = (c['iran_method'], '/articles/iran-announced-rates/') if key == 'iran' else (
            c['nizip_report'], '/news/nizip-kernels/')
        out += toolsbar([(esc(c['all_prices']), '/prices/'), (esc(guide[0]), guide[1])])
        out += latest_price_sections(keys=(key,))
        if key == 'nizip': out += '<!--turkey-compare-full--><!--price-alert-nizip-->'
        out += f'<p class="details">{esc(c[key+"_guide"])}</p>'
        labels = 'Iran Iranian pistachio domestic toman kilo Fandoghi Akbari Ahmad Aghaei' if key == 'iran' else 'Türkiye Turkey Nizip Antep fıstığı TRY kg Boz kavlak HMS HTS'
        make(url, heading, desc, out, section='prices', labels=labels)


def prices_page():
    out=title('Market watch','Pistachio prices','Latest published rates by market. Each list shows its observation date, currency and price basis.')
    out+='<nav class="trade-shortcuts price-shortcuts" aria-label="Choose a market"><a href="#iran">Iran</a><a href="#nizip">Türkiye</a><a href="#spain">Spain</a><a href="#greece">Greece</a><a href="#us">United States</a><a href="#it">Italy</a><a href="#cn">China</a><a href="#units">Unit converter</a></nav>'
    links=''.join(f'<li><a class="textlink" href="/articles/{slug}/">{esc(stories[slug]["title"])}</a></li>' for slug in BUYER_GUIDE_SOURCES)
    out+='<!--buyer-links-start--><section class="price-buyer-guides" aria-labelledby="price-buyer-title"><h2 id="price-buyer-title">Wholesale buying guides</h2><ul>'+links+'</ul></section><!--buyer-links-end-->'
    out+=latest_price_sections()+'<!--turkey-compare-summary-->'+western_price_sections()+china_price_section()+'<!--newsletter-prices--><!--price-alert-prices-->'
    out+=inline_ad('prices')
    out+=block('units','Compare price units','This calculator changes weight units while keeping the currency and product unchanged.',"""<div class="convert"><label>Quoted price<input id="amount" type="number" min="0" step="any" value="11.30" inputmode="decimal"></label>
    <label>Currency<select id="currency"><option>EUR</option><option>USD</option><option>TRY</option><option>IRR</option><option>AUD</option><option>GBP</option><option>CNY</option></select></label>
    <label>Per<select id="weight"><option value="1">Kilogram</option><option value="0.45359237">Pound</option><option value="1000">Tonne</option></select></label>
    <output id="result" for="amount weight currency" aria-live="polite"></output></div>""")
    make('/prices/','Pistachio prices','Latest published rates by market. Each list shows its observation date, currency and price basis.',out,labels='Nizip Turkish lira Reus Kerman Albacete Jaén Thessaly Iran Fandoghi Akbari Ahmad Aghaei Kaleh Ghouchi toman unit calculator')
def product_page():
    out=title('Product guide','Pistachios & ingredients','Follow the nut from the shell to the factory. Each entry identifies a trade code, a market observation or a specific product formulation.')
    out+=toolsbar([(esc(a),'#'+slug(a)) for a,*_ in products])
    for name,picture,category,desc,metric,note,keys,linked in products:
        url=slug(name)
        out+=f"""<section class="product" id="{url}">{pic(picture)}<div><div class="kicker">{esc(category)}</div><h2>{esc(name)}</h2><p>{esc(desc)}</p>
        <div class="fact"><strong>{esc(metric)}</strong><p>{esc(note)}</p></div>{cited(keys)}
        <a class="textlink" href="{path(stories[linked])}">{esc(stories[linked]['title'])}</a></div></section>"""
        index.append([name,'/products/#'+url,'Product',category,desc])
    make('/products/','Pistachios and derivatives','In-shell nuts, kernels, roasted products, paste, cream, granules and flour.',out)
def sources_page():
    out=title('Reference desk','Sources','Open the underlying publications, trade tables and product specifications. Dates refer to source releases or reporting periods.')
    out+='<section data-filterable>'+line_filter('Find a source, country or product')
    out+=section('Primary sources to follow')
    pinned=('ipaArchive','cali','niz','mapaArchive','rasff')
    remaining=[k for k in refs if k not in pinned]
    order=[k for k in pinned if k in refs]+remaining
    for k in order:
        if remaining and k==remaining[0]:
            out+=section('Other references')
        publisher,item,period,url=refs[k]
        if k in ('cali','niz'):
            period='Monthly' if k=='cali' else 'Trading days'
        out+=f'<a rel="noopener noreferrer" target="_blank" data-item class="source" href="{esc(url)}"><b>{esc(publisher)}</b><span>{esc(item)}</span><span>{esc(period)}</span></a>'
    out+='<p data-empty hidden>No matching sources.</p></section>'
    make('/sources/','Sources','Original data providers and reporting references.',out)
    out=title('About this edition','How to read the data','19 December 2026 · International edition')+"""<div class="prose">
    <h2>What is current?</h2><p>This edition is a dated snapshot. We order news by the source date or end of the reporting period shown on each story. Editors choose the top stories separately. News, articles and the tables are available without a subscription. There is no live exchange or Trade Map feed.</p>
    <h2>Customs records</h2><p>Annual data come from the World Bank’s WITS interface to UN Comtrade. HS 1988/92 code 080250 combines fresh or dried in-shell and shelled pistachios. Values are in current US dollars. We convert kilograms to metric tonnes by dividing by 1,000. A unit value divides reported US dollars by reported kilograms. Varying product mixes and freight terms affect that ratio.</p>
    <p>The country selection is partial. A dash means we do not have a usable observation. Where the source lists a positive value with zero weight we leave weight and unit value blank. Percentage changes compare the same measure with its previous period. A bilateral record is attributed to the reporting importer. Adding it to a national total would double count.</p>
    <h2 id="iran-export-method">Iran exports</h2><p>Iran: 2024 and 2025 are Gregorian-year estimates, not official annual returns. Net weight sums in-shell and kernel shipments from IPA reports, with the December–January boundary month split by calendar days. Values apply the corresponding Iranian customs-period unit values by product form.</p>
    <p><a href="https://www.iranpistachio.org/en/statistical-archive/previous-years">Iran Pistachio Association</a></p>
    <h2>Contracts, shipments and crops</h2><p>We distinguish exchange registrations, reported contracts and indicative market quotations. A handler shipment may reach customs in another period. Agricultural statistics use their publisher’s reporting season. Forecasts, new plantings and bearing areas each describe a different stage of production.</p>
    <h2>Ingredients</h2><p>The two modern fresh or dried pistachio headings separate in-shell nuts and kernels. Broad processed food headings can include other nuts or formulations. We use named product specifications and individual market reports for derivatives when separate customs data are unavailable.</p>
    <h2>Editorial policy</h2><p>MEVERDI’s summaries link to the underlying material. Editorial illustrations do not document specific events. Commercial examples describe a supplier’s product. The small slot marked Advertisement currently promotes ARANIK and is separate from editorial coverage.</p>
    <h2>Corrections</h2><p>Send the page link, the disputed figure and its source to <a class="textlink" href="mailto:editor@meverdi.com">editor@meverdi.com</a>.</p></div>"""+toolsbar([('Source directory','/sources/'),('Trade tables','/trade/')])
    make('/methodology/','How to read the data','Reporting periods, price types, trade coverage and corrections.',out)
    out=title('Advertisement','Advertise with MEVERDI','Clearly labelled placements for businesses in the pistachio trade.')+"""<div class="prose"><h2>Placement</h2><p>The main banner sits alongside the masthead on desktop and follows the headlines on the mobile front page. Additional placements are available between news and articles on the home page, and below the market tables before the converter on the prices page. Advertising is labelled and separate from editorial coverage and market data.</p><h2>Enquiries</h2><p>Include your business name, destination link, target market and preferred dates.</p><a class="btn" href="mailto:info@meverdi.com?subject=MEVERDI%20advertising">info@meverdi.com</a></div>"""
    make('/advertise/','Advertise with MEVERDI','Advertising enquiries for companies in the pistachio industry.',out)
def about_page():
    label, heading, description, scope, scope_text, method, method_text, contact, contact_text = ABOUT_COPY['en']
    out = title(label, heading, description) + (
        '<div class="prose">'
        f'<h2>{esc(scope)}</h2><p>{esc(scope_text)}</p>'
        f'<h2>{esc(method)}</h2><p>{esc(method_text)}</p>'
        f'<h2>{esc(contact)}</h2><p>{esc(contact_text)}</p>'
        '<p><a class="textlink" href="mailto:editor@meverdi.com">editor@meverdi.com</a></p></div>'
    )
    out += toolsbar([('Prices', '/prices/'), ('Trade data', '/trade/'), ('Sources', '/sources/'), ('Methodology', '/methodology/')])
    make(ABOUT_PATH, heading, description, out, labels='MEVERDI pistachio market editorial data sources')


def compile_edition():
    home()
    archive(news,'news')
    archive(sorted(ARTICLES, key=lambda a: 0 if a['slug'] in SERIES_SLUGS else 1 if a['slug'] in BUYER_GUIDE_SOURCES else 2 if a['slug'] in ('organic-pistachios','iran-announced-rates','pistachio-coa') else 3),'articles')
    for s in news+ARTICLES:story_page(s)
    markets()
    make('/events/', EVENTS_TITLE, EVENTS_INTRO, calendar_markup(title, line_filter), labels='pistachio exhibitions fairs food trade calendar 2027')
    trade_page()
    prices_page()
    price_landing_pages()
    product_page()
    sources_page()
    about_page()
    generated_assets['index.js']=('window.edition='+json.dumps(index,ensure_ascii=False)+';\n').encode('utf-8')

compile_edition()
