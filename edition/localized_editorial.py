"""Localized editorial summaries and trade tables, using original reporting and figures."""
from html import unescape, escape as literal_escape
from html.parser import HTMLParser
import json, re
from django.http import Http404
from django.utils.html import escape
from .build import base, pages, stories, cited
from .market_landing_copy import MARKET_PUBLIC_PATHS
from .about import ABOUT_PATH

DATA = json.loads((base / 'localized_content.json').read_text())
UI, EDITORIAL, TRADE = (DATA[k] for k in ('ui','editorial','trade'))
from .buyer_guides import BUYER_GUIDE_TEXT
for _lang, _entries in BUYER_GUIDE_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .editorial_series import SERIES_TEXT
for _lang, _entries in SERIES_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .iran_news import IRAN_NEWS
for _lang, _entries in IRAN_NEWS.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261225 import DAILY_TEXT
for _lang, _entries in DAILY_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261226 import DAILY_TEXT as DAY26_TEXT
for _lang, _entries in DAY26_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .turkey_weekly import WEEKLY_TEXT
for _lang, _entries in WEEKLY_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261227 import DAILY_TEXT as DAY27_TEXT
for _lang, _entries in DAY27_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261228 import DAILY_TEXT as DAY28_TEXT
for _lang, _entries in DAY28_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261229 import DAILY_TEXT as DAY29_TEXT
for _lang, _entries in DAY29_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)

from .daily_news_20261230 import DAILY_TEXT as DAY30_TEXT
for _lang, _entries in DAY30_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20261231 import DAILY_TEXT as DAY31_TEXT
for _lang, _entries in DAY31_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
from .daily_news_20270101 import DAILY_TEXT as JAN1_TEXT
for _lang, _entries in JAN1_TEXT.items():
    if _lang != 'en':
        EDITORIAL[_lang].update(_entries)
TOP = ('/news/','/articles/','/trade/')
TRADE_TITLE='Pistachio trade and production'
TRADE_DESC='Annual imports and exports, selected bilateral flows and monthly shipment data.'

def available(lang, page):
    if page in ('/','/prices/','/markets/','/events/', ABOUT_PATH, *MARKET_PUBLIC_PATHS):
        return True
    if not lang or lang == 'en':
        return page in TOP or (page.strip('/').split('/')[-1] in stories and page in pages)
    if page == '/trade/':
        return lang in TRADE
    parts = page.strip('/').split('/')
    if len(parts)==1 and page in TOP:
        return any(stories[slug]['kind']==parts[0] for slug in EDITORIAL.get(lang, {}) if slug in stories)
    return len(parts)==2 and parts[1] in EDITORIAL.get(lang,{}) and stories.get(parts[1],{}).get('kind')==parts[0]

def public_paths(languages):
    originals=TOP+tuple(f'/{s["kind"]}/{slug}/' for slug,s in stories.items())
    return [(lang,p) for lang in languages for p in ('/','/prices/','/markets/','/events/', ABOUT_PATH, *MARKET_PUBLIC_PATHS, *originals) if available(lang,p)]

def linked_title(lang, kind, t):
    return t.get(kind,kind)

def context(lang, page, t, url):
    ui=UI[lang]
    if page == '/trade/':
        return TRADE[lang][TRADE_TITLE],TRADE[lang][TRADE_DESC],trade(lang)
    parts=page.strip('/').split('/')
    kind=parts[0]
    if kind not in ('news','articles') or len(parts)>2 or not available(lang,page):
        raise Http404
    archive=url(lang, f'/{kind}/')
    if len(parts)==1:
        title=linked_title(lang,kind,t)
        sub=ui[0 if kind=='news' else 1]
        rows=[]
        for slug,data in sorted(EDITORIAL[lang].items(), key=lambda pair:stories[pair[0]]['date'],reverse=True):
            original=stories[slug]
            if original['kind']!=kind:
                continue
            href=url(lang,f'/{kind}/{slug}/')
            date=escape(original['date'])
            rows.append(f'<article style="margin-block:18px"><time datetime="{date}">{date}</time><h2><a href="{href}">{escape(data["title"])}</a></h2><p>{escape(data["deck"])}</p></article>')
        return title,sub,'<section class="datablock">' + ''.join(rows) + '</section>'
    slug=parts[1]
    original=stories[slug]
    data=EDITORIAL[lang][slug]
    paragraphs=''.join(f'<h2>{escape(line[2:])}</h2>' if line.startswith('# ') else f'<p>{escape(line)}</p>' for line in data['copy'].splitlines() if line.strip())
    date=escape(original['date'])
    date_label=escape(ui[2])
    article=f'<article class="datablock"><nav><a href="{archive}">{escape(t[kind])}</a></nav><p class="details">{date_label} · <time datetime="{date}">{date}</time></p><div class="prose">{paragraphs}</div><div class="footnotes"><h2>{escape(t["sources"])}</h2>{cited(original["refs"])}</div><p><a class="textlink" href="{page}" hreflang="en">{escape(ui[3])}</a></p></article>'
    return data['title'],data['deck'],article

class TradeTranslator(HTMLParser):
    """Translate displayed copy, never data, URL attributes, CSV or selector values."""
    def __init__(self, mapping):
        super().__init__(convert_charrefs=False)
        self.mapping=mapping
        self.result=[]
        self.parts=[]
    def flush(self):
        raw=''.join(self.parts)
        self.parts.clear()
        k=unescape(raw).strip()
        if k and k in self.mapping:
            self.result.append(raw[:len(raw)-len(raw.lstrip())]+literal_escape(self.mapping[k])+raw[len(raw.rstrip()):])
        else:
            self.result.append(raw)
    def start(self, attrs, raw):
        self.flush()
        def change(m):
            attr,value=m.groups()
            target=self.mapping.get(unescape(value))
            return m.group(0) if not target else f'{attr}="{literal_escape(target, quote=True)}"'
        self.result.append(re.sub(r'(aria-label|placeholder|title)="([^"]*)"',change,raw))
    def handle_starttag(self,tag,attrs): self.start(attrs,self.get_starttag_text())
    def handle_startendtag(self,tag,attrs): self.start(attrs,self.get_starttag_text())
    def handle_endtag(self,tag): self.flush(); self.result.append(f'</{tag}>')
    def handle_data(self,data): self.parts.append(data)
    def handle_entityref(self,name): self.parts.append(f'&{name};')
    def handle_charref(self,name): self.parts.append(f'&#{name};')
    def close(self):
        super().close()
        self.flush()

TRADE_FILTER=r"""<script>(()=>{for(const p of document.querySelectorAll('[data-filterable]')){const q=p.querySelector('[data-query]'),s=p.querySelector('[data-group]'),out=p.querySelector('[data-count]'),none=p.querySelector('[data-empty]'),rows=[...p.querySelectorAll('tbody tr')];if(!q)continue;function clean(x){return x.toLocaleLowerCase().normalize('NFD').replace(/\p{M}/gu,'').trim()}function show(){let n=0;let a=s&&s.selectedIndex>0?s.selectedOptions[0].textContent:'';for(const r of rows){const origin=r.cells[0].textContent,partner=p.hasAttribute('data-pairs')?r.cells[1].textContent:'';r.hidden=(a&&clean(a)!==clean(origin))||!clean(origin+' '+partner).includes(clean(q.value));if(!r.hidden)n++}if(out)out.textContent=n;if(none)none.hidden=n!==0}q.addEventListener('input',show);s?.addEventListener('change',show);show()}})();</script>"""

def trade(lang):
    original=pages['/trade/'].split('<main id="main" class="wrap">',1)[1].split('</main>',1)[0]
    stage=TradeTranslator(TRADE[lang])
    stage.feed(original)
    stage.close()
    translated=''.join(stage.result)
    # The shared shell provides the localized page heading already.
    translated=re.sub(r'^<header class="intro">.*?</header>','',translated,count=1,flags=re.S)
    return translated+TRADE_FILTER

