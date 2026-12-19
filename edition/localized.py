"""Human-translated public home and price tables; the articles remain at English URLs."""
import json
from django.conf import settings
from django.http import Http404, HttpResponse
from django.utils.html import escape
from django.views.decorators.http import require_safe
from .build import base, latest_price_sections
from . import localized_editorial as editorial
from .market_landing_copy import LOCALED

KEYS = """name home prices news articles trade markets products sources method language english home_title home_intro prices_intro_title prices_intro iran turkey spain greece product form size toman usd low high mean weight trades market eur open closed dried iran_note fx_note tr_note es_note gr_note viewprice explore english_note""".split()
LOCALES = {code: dict(zip(KEYS, terms.split('|'), strict=True)) for code, terms in json.loads((base / 'locales.json').read_text()).items()}
LABELS = {'en':'English', **{code: obj['name'] for code, obj in LOCALES.items()}}
LANG_TAG = {'zh':'zh-Hans'}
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

PRICE_LABELS = {
    'fa': ('نوع، بازار یا گرید', 'آخرین نرخ / کیلوگرم', 'تومان', 'میانگین اعلام‌شده برای هر دسته نمایش داده می‌شود.'),
    'tr': ('Tür, pazar veya sınıf', 'Son fiyat / kg', 'tümen', 'Her kategori için bildirilen ortalama gösterilir.'),
    'ar': ('النوع أو السوق أو الدرجة', 'أحدث سعر / كغ', 'تومان', 'يعرض الجدول المتوسط المبلّغ عنه لكل فئة.'),
    'ru': ('Вид, рынок или класс', 'Последняя цена / кг', 'томан', 'Показано заявленное среднее для каждой категории.'),
    'zh': ('类型、市场或等级', '最新价格 / 千克', '土曼', '表中列出各成交类别公布的均价。'),
    'it': ('Tipo, mercato o categoria', 'Ultimo prezzo / kg', 'toman', 'Per ogni categoria è riportato il prezzo medio pubblicato.'),
    'de': ('Art, Markt oder Klasse', 'Letzter Preis / kg', 'Toman', 'Angegeben ist der gemeldete Durchschnitt je Kategorie.'),
}

def price_tables(lang, t, *, keys=None):
    basis, price, toman, _ = PRICE_LABELS[lang]
    return latest_price_sections({
        'headings': (t['product'], basis, price),
        'titles': tuple(t[k] for k in ('turkey', 'spain', 'greece', 'iran')),
        'notes': (LOCALED[lang]['nizip_note'], t['es_note'], t['gr_note'], t['iran_note']),
        'toman': toman, 'fx': t['fx_note'], 'dried': t['dried'], 'open': t['open'], 'closed': t['closed'],
    }, VARIETIES.get(lang), TR_PRODUCTS[lang], keys=keys)

@require_safe
def localized_page(request, lang, page):
    if lang not in LOCALES or not editorial.available(lang,page):
        raise Http404
    from .shared_layout import render_shared
    from .views import additional_publications
    return render_shared(request, lang, page, additional_publications)
