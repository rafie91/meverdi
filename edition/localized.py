"""Human-translated public home and price tables; the articles remain at English URLs."""
import json
from django.conf import settings
from django.http import Http404, HttpResponse
from django.utils.html import escape
from django.views.decorators.http import require_safe
from .build import base, latest_price_sections, session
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

TR_EXTRA_NAMES = ('Boz kavlak · grade 2', 'Kırmızı kabuklu', 'Meverdi kavlak', 'Siirt kırmızı kabuklu', 'Boz kernel', 'Kırmızı kernel · grade 2', 'Siirt roasted in-shell')
TR_EXTRA = {'fa': ('بوز کاولاک درجه ۲', 'قرمزی پوست\u200cدار', 'مِوِردی کاولاک', 'قرمزی پوست\u200cدار سیرت', 'مغز بوز', 'مغز قرمزی درجه ۲', 'پسته پوست\u200cدار برشته سیرت'), 'tr': ('Boz kavlak, 2. kalite', 'Kırmızı kabuklu', 'Meverdi kavlak', 'Siirt kırmızı kabuklu', 'Boz iç', 'Kırmızı iç, 2. kalite', 'Siirt kavrulmuş kabuklu'), 'ar': ('بوز كافلاك، درجة 2', 'كيرمزي بقشره', 'ميفردي كافلاك', 'سيرت كيرمزي بقشره', 'لب بوز', 'لب كيرمزي، درجة 2', 'فستق سيرت محمص بقشره'), 'ru': ('Боз кавлак, класс 2', 'Кырмызы в скорлупе', 'Меверди кавлак', 'Сиирт Кырмызы в скорлупе', 'Ядра Боз', 'Ядра Кырмызы, класс 2', 'Жареные Сиирт в скорлупе'), 'zh': ('Boz Kavlak，二级', 'Kırmızı 带壳', 'Meverdi Kavlak', 'Siirt Kırmızı 带壳', 'Boz 果仁', 'Kırmızı 果仁，二级', 'Siirt 烘烤带壳'), 'it': ('Boz kavlak, 2ª scelta', 'Kırmızı in guscio', 'Meverdi kavlak', 'Siirt Kırmızı in guscio', 'Sgusciati Boz', 'Sgusciati Kırmızı, 2ª scelta', 'Siirt tostati in guscio'), 'de': ('Boz kavlak, Güteklasse 2', 'Kırmızı in Schale', 'Meverdi kavlak', 'Siirt Kırmızı in Schale', 'Boz-Kerne', 'Kırmızı-Kerne, Güteklasse 2', 'Geröstete Siirt in Schale')}
TR_LABELS = {lang: {**dict(zip((row[0] for row in session), names, strict=True)), **dict(zip(TR_EXTRA_NAMES, TR_EXTRA[lang], strict=True))} for lang,names in TR_PRODUCTS.items()}

for lang, names in {'fa': ('بوز کاولاک سیرت', 'کاولاک سیرت'), 'tr': ('Siirt Boz kavlak', 'Siirt kavlak'), 'ar': ('سيرت بوز كافلاك', 'سيرت كافلاك'), 'ru': ('Сиирт Боз кавлак', 'Сиирт кавлак'), 'zh': ('Siirt Boz Kavlak', 'Siirt Kavlak'), 'it': ('Siirt Boz kavlak', 'Siirt kavlak'), 'de': ('Siirt Boz kavlak', 'Siirt kavlak')}.items():
    TR_LABELS[lang].update(zip(("Siirt Boz kavlak", "Siirt kavlak"), names, strict=True))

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

for _lang, _grades in {
 'fa': ('قرمزی پوست‌دار درجه ۲','مغز بوز درجه ۲'),
 'tr': ('Kırmızı kabuklu, 2. kalite','Boz iç, 2. kalite'),
 'ar': ('كيرمزي بقشره، درجة 2','لب بوز، درجة 2'),
 'ru': ('Кырмызы в скорлупе, класс 2','Ядра Боз, класс 2'),
 'zh': ('Kırmızı 带壳，二级','Boz 果仁，二级'),
 'it': ('Kırmızı in guscio, 2ª scelta','Sgusciati Boz, 2ª scelta'),
 'de': ('Kırmızı in Schale, Güteklasse 2','Boz-Kerne, Güteklasse 2'),
}.items():
    TR_LABELS[_lang].update(dict(zip(('Kırmızı kabuklu · grade 2','Boz kernel · grade 2'),_grades)))
for _lang, _label in {'fa': 'مغز قرمزی برشته', 'tr': 'Kavrulmuş kırmızı iç', 'ar': 'لب كيرمزي محمص', 'ru': 'Жареные ядра Кырмызы', 'zh': '烘烤红皮果仁', 'it': 'Sgusciati rossi tostati', 'de': 'Geröstete rote Kerne'}.items():
    TR_LABELS[_lang]['Roasted red kernel'] = _label
for _lang, _names in {'fa': ('آنا چیتلاک برشته با پوست', 'چیتلاک کاولاک'), 'tr': ('Ana çıtlak kavrulmuş', 'Çıtlak kavlak'), 'ar': ('آنا تشيتلاك محمص بقشره', 'تشيتلاك كافلاك'), 'ru': ('Жареные Ana Çıtlak в скорлупе', 'Çıtlak кавлак'), 'zh': ('Ana Çıtlak 烘烤带壳', 'Çıtlak Kavlak'), 'it': ('Ana Çıtlak tostati in guscio', 'Çıtlak kavlak'), 'de': ('Ana Çıtlak geröstet in Schale', 'Çıtlak kavlak')}.items():
    TR_LABELS[_lang].update(zip(("Ana Çıtlak roasted in-shell", "Çıtlak kavlak"), _names, strict=True))
PRICE_LABELS = {
    'fa': ('نوع، بازار یا گرید', 'آخرین نرخ / کیلوگرم', 'تومان', 'میانگین اعلام‌شده برای هر دسته نمایش داده می‌شود.'),
    'tr': ('Tür, pazar veya sınıf', 'Son fiyat / kg', 'tümen', 'Her kategori için bildirilen ortalama gösterilir.'),
    'ar': ('النوع أو السوق أو الدرجة', 'أحدث سعر / كغ', 'تومان', 'يعرض الجدول المتوسط المبلّغ عنه لكل فئة.'),
    'ru': ('Вид, рынок или класс', 'Последняя цена / кг', 'томан', 'Показано заявленное среднее для каждой категории.'),
    'zh': ('类型、市场或等级', '最新价格 / 千克', '土曼', '表中列出各成交类别公布的均价。'),
    'it': ('Tipo, mercato o categoria', 'Ultimo prezzo / kg', 'toman', 'Per ogni categoria è riportato il prezzo medio pubblicato.'),
    'de': ('Art, Markt oder Klasse', 'Letzter Preis / kg', 'Toman', 'Angegeben ist der gemeldete Durchschnitt je Kategorie.'),
}

def turkish_price_intro():
    """Summarize only the most recent actual exchange observations."""
    from .build import NIZIP_LATEST, nizip_observation_date, nizip_fx_date, market_usd
    day = nizip_observation_date()
    rows = [(p, k, v) for (p, k), (v, d) in NIZIP_LATEST.items() if d == day]
    order = {'Boz kavlak': 0, 'Kırmızı kabuklu': 1}
    rows.sort(key=lambda row: (order.get(row[0], 2), row[1] != 'HMS'))
    def amount(value):
        return f'{value:,.2f}'.translate(str.maketrans(',.', '.,'))
    def date_tr(value):
        return '.'.join(reversed(value.split('-')))
    from decimal import Decimal
    lines = [f'{TR_LABELS["tr"].get(p,p)} ({k}) {amount(Decimal(v))} TL/kg ({amount(market_usd(v,"TRY",nizip_fx_date(day)))} USD/kg)'
             for p,k,v in rows[:2]]
    return (f'Nizip Ticaret Borsası, {date_tr(day)}: ' + '; '.join(lines)
            + f'. ECB kuru: {date_tr(nizip_fx_date(day))}.')

def price_tables(lang, t, *, keys=None):
    basis, price, toman, _ = PRICE_LABELS[lang]
    titles = tuple(t[k] for k in ('turkey', 'spain', 'greece', 'iran'))
    if lang == 'tr':
        titles = ('Nizip Ticaret Borsası Antep Fıstığı Fiyatları', *titles[1:])
    return latest_price_sections({
        'headings': (t['product'], basis, price),
        'titles': titles,
        'notes': (LOCALED[lang]['nizip_note'], t['es_note'], t['gr_note'], t['iran_note']),
        'toman': toman, 'fx': t['fx_note'], 'dried': t['dried'], 'open': t['open'], 'closed': t['closed'],
    }, VARIETIES.get(lang), TR_LABELS[lang], keys=keys)

@require_safe
def localized_page(request, lang, page):
    if lang not in LOCALES or not editorial.available(lang,page):
        raise Http404
    from .shared_layout import render_shared
    from .views import additional_publications
    return render_shared(request, lang, page, additional_publications)
