"""Human-translated public home and price tables; the articles remain at English URLs."""
import json
from django.conf import settings
from django.http import Http404, HttpResponse
from django.utils.html import escape
from django.views.decorators.http import require_safe
from .build import base, IRAN_ROWS, IRAN_FX, SPAIN_QUOTES, GREECE_QUOTES, session, refs, table, src
from . import localized_editorial as editorial

KEYS = """name home prices news articles trade markets products sources method language english home_title home_intro prices_intro_title prices_intro iran turkey spain greece product form size toman usd low high mean weight trades market eur open closed dried iran_note fx_note tr_note es_note gr_note viewprice explore english_note""".split()
LOCALES = {code: dict(zip(KEYS, terms.split('|'), strict=True)) for code, terms in json.loads((base / 'locales.json').read_text()).items()}
LABELS = {'en':'English', **{code: obj['name'] for code, obj in LOCALES.items()}}
LANG_TAG = {'zh':'zh-Hans'}
DATES = {
 'fa':['۱۳ دسامبر','۱۴ دسامبر','۱۵ دسامبر','۱۶ دسامبر'], 'tr':[f'{d} Ara' for d in range(13,17)],
 'ar':[f'{d} ديسمبر' for d in range(13,17)], 'ru':[f'{d} дек.' for d in range(13,17)],
 'zh':[f'12月{d}日' for d in range(13,17)], 'it':[f'{d} dic' for d in range(13,17)],
 'de':[f'{d}. Dez.' for d in range(13,17)]}
VARIETIES = {
 'fa': dict(zip(('Fandoghi','Akbari','Ahmad Aghaei','Kaleh Ghouchi'),('فندقی','اکبری','احمدآقایی','کله‌قوچی'))),
 'ar': dict(zip(('Fandoghi','Akbari','Ahmad Aghaei','Kaleh Ghouchi'),('فندقي','أكبري','أحمد آقائي','كله قوچي'))),
 'ru': dict(zip(('Fandoghi','Akbari','Ahmad Aghaei','Kaleh Ghouchi'),('Фандоги','Акбари','Ахмад Агаи','Кале Гучи'))),
 'zh': dict(zip(('Fandoghi','Akbari','Ahmad Aghaei','Kaleh Ghouchi'),('法恩多吉（Fandoghi）','阿克巴里（Akbari）','艾哈迈德·阿加伊（Ahmad Aghaei）','卡莱古奇（Kaleh Ghouchi）')))}
TR_PRODUCTS = {
 'fa':['بوز کاولاک','بوز کاولاک','پوست‌دار برشته','قرمزی کاولاک','قرمزی کاولاک','مغز بوز درجه ۱','مغز بوز درجه ۱','مغز قرمزی','مغز قرمزی درجه ۱','مغز مِوِردی','مغز مِوِردی'],
 'tr':['Boz kavlak','Boz kavlak','Kavrulmuş kabuklu','Kırmızı kavlak','Kırmızı kavlak','Boz iç, 1. kalite','Boz iç, 1. kalite','Kırmızı iç','Kırmızı iç, 1. kalite','Meverdi iç','Meverdi iç'],
 'ar':['بوز كافلاك','بوز كافلاك','فستق محمص بقشره','كيرمزي كافلاك','كيرمزي كافلاك','لب بوز، درجة 1','لب بوز، درجة 1','لب كيرمزي','لب كيرمزي، درجة 1','لب ميفردي','لب ميفردي'],
 'ru':['Боз кавлак','Боз кавлак','Жареные в скорлупе','Кырмызы кавлак','Кырмызы кавлак','Ядра Боз, класс 1','Ядра Боз, класс 1','Ядра Кырмызы','Ядра Кырмызы, класс 1','Ядра Меверди','Ядра Меверди'],
 'zh':['Boz Kavlak','Boz Kavlak','烘烤带壳','Kırmızı Kavlak','Kırmızı Kavlak','Boz 果仁，一级','Boz 果仁，一级','Kırmızı 果仁','Kırmızı 果仁，一级','Meverdi 果仁','Meverdi 果仁'],
 'it':['Boz kavlak','Boz kavlak','Tostati in guscio','Kırmızı kavlak','Kırmızı kavlak','Sgusciati Boz, 1ª scelta','Sgusciati Boz, 1ª scelta','Sgusciati Kırmızı','Sgusciati Kırmızı, 1ª scelta','Sgusciati Meverdi','Sgusciati Meverdi'],
 'de':['Boz kavlak','Boz kavlak','Geröstet, in Schale','Kırmızı kavlak','Kırmızı kavlak','Boz-Kerne, Güteklasse 1','Boz-Kerne, Güteklasse 1','Kırmızı-Kerne','Kırmızı-Kerne, Güteklasse 1','Meverdi-Kerne','Meverdi-Kerne']}

def localized_url(lang, page):
    return page if lang == 'en' else '/' + lang + page

def alternates(site, page):
    options = [code for code in LABELS if editorial.available(code,page)]
    if len(options)<2:
        return ''
    return ''.join(f'<link rel="alternate" hreflang="{LANG_TAG.get(code, code)}" href="{escape(site + localized_url(code, page))}">' for code in options) + f'<link rel="alternate" hreflang="x-default" href="{escape(site + page)}">'

def language_picker(lang, page):
    caption = LOCALES.get(lang, {}).get('language','Language')
    route=lambda code: localized_url(code,page) if editorial.available(code,page) else localized_url(code,'/')
    return f'<nav aria-label="{escape(caption)}" class="wrap" style="display:flex;flex-wrap:wrap;gap:6px 15px;padding-block:7px;font-size:.88rem"><b>{escape(caption)}</b>' + ''.join(f'<a href="{route(code)}" lang="{LANG_TAG.get(code,code)}" hreflang="{LANG_TAG.get(code,code)}"' + (' aria-current="true"' if code == lang else '') + f'>{escape(label)}</a>' for code,label in LABELS.items()) + '</nav>'

def detail_block(id, title, note, content):
    return f'<section class="datablock" id="{id}"><div class="sectionhead"><h2>{escape(title)}</h2></div><p class="details">{escape(note)}</p>{content}</section>'

def price_tables(lang,t):
    iran = []
    for variety,form,size,raw in IRAN_ROWS:
        if variety == 'Dried unripe pistachios':
            name = t['dried']
            form = '—'
        else:
            name = VARIETIES.get(lang, {}).get(variety, variety)
            form = t['open' if form == 'Open shell' else 'closed']
        bounds = [int(x.replace(',','')) for x in raw.split('–')]
        precision = 3 if max(bounds) < min(rate for _,rate in IRAN_FX) else 2
        amounts = ['–'.join(f'{value/rate:.{precision}f}' for value in bounds) for _,rate in IRAN_FX]
        iran.append([escape(name),escape(form),f'<bdi>{escape(size)}</bdi>',f'<bdi>{escape(raw)}</bdi>', *[f'<bdi>{a}</bdi>' for a in amounts]])
    headings = [t[x] for x in ('product','form','size','toman')] + [f'{d} · {t["usd"]}' for d in DATES[lang]]
    fx = ' · '.join(f'{d}: <bdi>{rate:,}</bdi>' for d,(_,rate) in zip(DATES[lang],IRAN_FX,strict=True))
    note = f'<p class="details">{escape(t["fx_note"])} <a class="textlink" href="https://www.tgju.org/profile/price_dollar_rl/history">TGJU</a><br>{fx}</p>'
    assert len(session)==len(TR_PRODUCTS[lang]), "Update translated Nizip labels when the published session changes"
    tr = [[escape(TR_PRODUCTS[lang][i]), escape(kind), *[f'<bdi>{value:,.2f}</bdi>' for value in (lo,hi,mean,weight)], trades] for i,(_,kind,lo,hi,mean,weight,trades) in enumerate(session)]
    es = [[escape(a),escape(b),c] for a,b,c in SPAIN_QUOTES]
    gr = [[t['open' if kind=='Open shell' else 'closed'], amount] for kind,_,amount in GREECE_QUOTES]
    return (detail_block('iran',t['iran'],t['iran_note'],table(headings,iran,t['iran'])+note)
        +detail_block('nizip',t['turkey'],t['tr_note'],table([t[k] for k in ('product','form','low','high','mean','weight','trades')],tr,t['turkey'])+f'<p>{src("niz")}</p>')
        +detail_block('spain',t['spain'],t['es_note'],table([t[k] for k in ('market','product','eur')],es,t['spain'])+f'<p>{src("weekly")}</p>')
        +detail_block('greece',t['greece'],t['gr_note'],table([t[k] for k in ('product','eur')],gr,t['greece'])+f'<p>{src("greeceDec")}</p>'))

@require_safe
def localized_page(request, lang, page):
    if lang not in LOCALES or not editorial.available(lang,page):
        raise Http404
    from .shared_layout import render_shared
    from .views import additional_publications
    return render_shared(request, lang, page, additional_publications)
