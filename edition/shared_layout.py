"""Localize the same compiled MEVERDI page design; retain its component tree."""
import html
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit
from django.conf import settings
from django.utils.cache import add_never_cache_headers
from django.http import HttpResponse
from .build import base, pages, stories, index, date, session
from . import localized_editorial as ed
from .buyer_guides import BUYER_GUIDE_UI, BUYER_GUIDE_SOURCES
from .editorial_photos import EDITORIAL_PHOTOS, PHOTO_CAPTIONS

UI = json.loads((base/'layout_ui.json').read_text())
DATE_TEXT = {
 'fa':('دسامبر','نوامبر','اکتبر','سپتامبر','اوت','ژوئیه','مه'),
 'tr':('Ara','Kas','Eki','Eyl','Ağu','Tem','May'),
 'ar':('ديسمبر','نوفمبر','أكتوبر','سبتمبر','أغسطس','يوليو','مايو'),
 'ru':('дек.','нояб.','окт.','сент.','авг.','июля','мая'),
 'zh':('12月','11月','10月','9月','8月','7月','5月'),
 'it':('dic','nov','ott','set','ago','lug','mag'),
 'de':('Dez.','Nov.','Okt.','Sept.','Aug.','Juli','Mai')}
EXTRA = {
 'fa':('آخرین نرخ‌های اعلام‌شده به تفکیک بازار','نرخ‌های اسپانیا','توافق یونان','معاملات نیزیپ','نرخ‌های ایران','نرخ اعلامی','شرایط توافق','تاریخ و مبنای نرخ روی هر جدول درج شده‌اند.','آمار تجارت','آگهی'),
 'tr':('Pazarlara göre en son yayımlanan fiyatlar','İspanya fiyatları','Yunanistan anlaşması','Nizip işlemleri','İran fiyatları','Açıklanan fiyat','Bildirilen anlaşma','Her tabloda tarih ve fiyatın dayanağı belirtilmiştir.','Ticaret verileri','Reklam'),
 'ar':('أحدث الأسعار المنشورة بحسب السوق','أسعار إسبانيا','اتفاق اليونان','معاملات نيزيب','أسعار إيران','السعر المعلن','الاتفاق المبلّغ عنه','يوضّح كل جدول التاريخ وأساس السعر.','بيانات التجارة','إعلان'),
 'ru':('Последние опубликованные цены по рынкам','Котировки Испании','Соглашение в Греции','Сделки в Низипе','Цены в Иране','Котировка','Цена соглашения','Дата и основа цены приведены в каждой таблице.','Торговые данные','Реклама'),
 'zh':('各市场最新公布的价格','西班牙报价','希腊协议价','尼济普成交','伊朗价格','公布报价','报告的协议价','各表均标明日期与价格口径。','贸易数据','广告'),
 'it':('Ultimi prezzi pubblicati per mercato','Quotazioni spagnole','Accordo greco','Scambi di Nizip','Prezzi iraniani','Quotazione','Accordo riportato','Ogni tabella indica la data e la base del prezzo.','Dati commerciali','Pubblicità'),
 'de':('Zuletzt veröffentlichte Preise nach Markt','Spanische Notierungen','Griechische Vereinbarung','Geschäfte in Nizip','Iranische Preise','Notierung','Gemeldete Vereinbarung','Jede Tabelle nennt Datum und Preisgrundlage.','Handelsdaten','Anzeige')}
TERM_KEYS='prices_intro_title home_title home_intro prices_intro'.split()
ARANIK_AD = {
 'fa': ('ARANIK · مغز، خمیر و کرم پسته', 'محصولات آرانیک'),
 'tr': ('ARANIK · Antep fıstığı içi, ezmesi ve kreması', 'ARANIK ürünleri'),
 'ar': ('ARANIK · لبّ الفستق ومعجونه وكريمته', 'منتجات أَرانيك'),
 'ru': ('ARANIK · Ядра, паста и крем из фисташек', 'Продукция ARANIK'),
 'zh': ('ARANIK · 开心果仁、开心果酱及涂抹酱', '查看 ARANIK 产品'),
 'it': ('ARANIK · Pistacchi sgusciati, pasta e crema', 'Prodotti ARANIK'),
 'de': ('ARANIK · Pistazienkerne, Paste und Creme', 'ARANIK-Produkte'),
}


MARKET_ROTATION_KEYS = ["Published prices rotate every 10 minutes. This is not a live price feed.","Boston wholesale · USDA","California · 1-lb packs","Rome wholesale · CAR","California · 18–20","California · Shelled","Market and date","Latest price per kg"]
MARKET_ROTATION_COPY = {
    "fa": ["نرخ‌های منتشرشده هر ۱۰ دقیقه عوض می‌شوند؛ این نرخ زنده نیست.","عمده‌فروشی بوستون · USDA","کالیفرنیا · بسته‌های یک پوندی","عمده‌فروشی رم · CAR","کالیفرنیا · سایز ۱۸–۲۰","کالیفرنیا · مغز پسته","بازار و تاریخ","آخرین نرخ / کیلوگرم"],
    "tr": ["Yayımlanmış fiyatlar 10 dakikada bir değişir; canlı fiyat akışı değildir.","Boston toptan · USDA","Kaliforniya · 1 lb paketler","Roma toptan · CAR","Kaliforniya · 18–20","Kaliforniya · Kabuksuz","Pazar ve tarih","Son fiyat / kg"],
    "ar": ["تُعرض أسعار منشورة مختلفة كل ١٠ دقائق؛ لا تُحدَّث الأسعار لحظيًا.","جملة بوسطن · USDA","كاليفورنيا · عبوات رطل واحد","جملة روما · CAR","كاليفورنيا · ١٨–٢٠","كاليفورنيا · فستق مقشّر","السوق والتاريخ","أحدث سعر / كغ"],
    "ru": ["Опубликованные цены меняются каждые 10 минут. Это не цены в реальном времени.","Опт в Бостоне · USDA","Калифорния · упаковки 1 фунт","Опт в Риме · CAR","Калифорния · 18–20","Калифорния · очищенные","Рынок и дата","Последняя цена / кг"],
    "zh": ["每 10 分钟轮播已发布报价，并非实时报价。","波士顿批发 · USDA","加州 · 1 磅包装","罗马批发 · CAR","加州 · 18–20","加州 · 去壳","市场与日期","每千克最新报价"],
    "it": ["Le quotazioni pubblicate ruotano ogni 10 minuti. Non sono prezzi in tempo reale.","Ingrosso Boston · USDA","California · Confezioni da 1 lb","Ingrosso Roma · CAR","California · 18–20","California · Sgusciati","Mercato e data","Ultimo prezzo / kg"],
    "de": ["Veröffentlichte Preise wechseln alle 10 Minuten. Es sind keine Echtzeitpreise.","Großhandel Boston · USDA","Kalifornien · 1-lb-Packungen","Großhandel Rom · CAR","Kalifornien · 18–20","Kalifornien · geschält","Markt und Datum","Letzter Preis / kg"],
}

CHINA_PRICE_KEYS = ["China","Shuangfu wholesale market · Chongqing","Pistachios · grade and origin not specified","Local wholesale quotation, not a national average."]
CHINA_PRICE_COPY = {
    "fa": ["چین","بازار عمده‌فروشی شوانگ‌فو · چونگ‌چینگ","پسته · گرید و مبدأ اعلام نشده","نرخ اعلامی یک بازار عمده‌فروشی است، نه میانگین چین."],
    "tr": ["Çin","Shuangfu toptan pazarı · Chongqing","Antep fıstığı · Sınıf ve menşe belirtilmedi","Yerel toptan fiyat; ulusal ortalama değildir."],
    "ar": ["الصين","سوق شوانغفو للجملة · تشونغتشينغ","فستق · لم تُذكر الدرجة أو المنشأ","سعر معلن في سوق جملة محلي، وليس متوسطًا وطنيًا."],
    "ru": ["Китай","Оптовый рынок Шуанфу · Чунцин","Фисташки · класс и происхождение не указаны","Местная оптовая котировка, не средняя по стране."],
    "zh": ["中国","双福国际农贸城 · 重庆","开心果 · 规格及产地未注明","当地批发市场报价，并非全国均价。"],
    "it": ["Cina","Mercato all’ingrosso Shuangfu · Chongqing","Pistacchi · Categoria e origine non indicate","Quotazione all’ingrosso locale, non una media nazionale."],
    "de": ["China","Großmarkt Shuangfu · Chongqing","Pistazien · Güteklasse und Herkunft nicht angegeben","Lokale Großhandelsnotierung, kein Landesdurchschnitt."],
}

class PageTranslator(HTMLParser):
    SENSITIVE_TEXT=('script','style')
    def __init__(self, mapping, link):
        super().__init__(convert_charrefs=False)
        self.mapping=mapping
        self.link=link
        self.result=[]
        self.parts=[]
        self.raw=None
    def flush(self):
        raw=''.join(self.parts)
        self.parts.clear()
        k=html.unescape(raw).strip()
        if self.raw is None and k in self.mapping:
            self.result.append(raw[:len(raw)-len(raw.lstrip())]+html.escape(self.mapping[k])+raw[len(raw.rstrip()):])
        else:
            self.result.append(raw)
    def start(self,tag,attrs,raw):
        self.flush()
        attrs=dict(attrs)
        if tag in self.SENSITIVE_TEXT:
            self.raw=tag
        # Never rewrite catalog assets, source URLs, canonical/alternate metadata, or original-language links.
        def replace(m):
            attr,quoted,value=m.groups()
            value=html.unescape(value)
            target=None
            if attr=='href' and tag=='a' and 'data-original' not in attrs:
                target=self.link(value)
            elif attr in ('aria-label','placeholder','title','alt') or (attr=='content' and tag=='meta' and attrs.get('name')=='description'):
                target=self.mapping.get(value)
            return m.group(0) if target is None else f'{attr}={quoted}{html.escape(target,quote=True)}{quoted}'
        self.result.append(re.sub(r'\b(href|aria-label|placeholder|title|alt|content)=(["\'])(.*?)\2',replace,raw))
    def handle_starttag(self,tag,attrs): self.start(tag,attrs,self.get_starttag_text())
    def handle_startendtag(self,tag,attrs): self.start(tag,attrs,self.get_starttag_text())
    def handle_endtag(self,tag):
        self.flush()
        self.result.append(f'</{tag}>')
        if self.raw==tag:
            self.raw=None
    def handle_data(self,data): self.parts.append(data)
    def handle_entityref(self,name): self.parts.append(f'&{name};')
    def handle_charref(self,name): self.parts.append(f'&#{name};')
    def handle_decl(self, decl): self.flush(); self.result.append('<!'+decl+'>')
    def handle_comment(self,data): self.flush(); self.result.append('<!--'+data+'-->')
    def close(self): super().close(); self.flush()

def render_shared(request, lang, page, extra_publications):
    from .localized import LOCALES, LABELS, LANG_TAG, localized_url, language_picker, alternates, price_tables, VARIETIES, TR_PRODUCTS
    t=LOCALES[lang]
    extra=EXTRA[lang]
    common={
      'Home':t['home'],'Prices':t['prices'],'News':t['news'],'Articles':t['articles'],'Trade data':t['trade'],
      'Growing regions':t['markets'],'Products':t['products'],'Sources':t['sources'],'Methodology':t['method'],
      'Pistachio news, prices and global trade':t['home_title'],
      'International coverage of pistachio orchards, prices, exports and food ingredients.':t['home_intro'],
      'Pistachio prices':t['prices_intro_title'],
      'ARANIK · Pistachio kernels, paste & cream':ARANIK_AD[lang][0], 'View ARANIK products':ARANIK_AD[lang][1],
      'Latest published prices for Spain, Türkiye, Greece and Iran.':extra[0],
      'Latest published rates by market. Each list shows its observation date, currency and price basis.':t['prices_intro'],
      'Market reporting by origin and topic.':ed.UI[lang][0 if page=='/news/' else 1],
      'Greece contract':extra[2],'Nizip trades':extra[3],'Spain quotes':extra[1],'Iran rates':extra[4],
      'Nizip · Boz 1':t['turkey'],'Reus · Kerman':t['spain'],'Thessaly · Open':t['greece'],
      'US exports':ed.TRADE[lang]['US export shipments'],'Front page':t['home'],
      'Filter by category':ed.TRADE[lang]['Filter by category'],
    }
    from .harvest import HARVEST_COPY
    translations={**ed.TRADE[lang],**UI[lang],**common,'Growing regions':HARVEST_COPY[lang]['Growing regions']}
    translations.update(BUYER_GUIDE_UI.get(lang, {}))
    from .iran_profile import translations as audit_translations
    translations.update(audit_translations(lang))
    from .about import about_translations
    translations.update(about_translations(lang))
    from .market_landing_copy import EN, LOCALED, ITALY_LOCALED, ITALY_PATH, PRICE_KEYS_BY_PATH
    translations.update({EN[key]: value for key, value in LOCALED[lang].items()})
    if page == '/prices/nizip/' and lang == 'tr':
        from .localized import turkish_price_intro
        translations[EN['nizip_deck']] = turkish_price_intro() + ' Borsa karşılaştırması ve 30/90 günlük fiyat geçmişi.'
    translations['MEVERDI editorial chart'] = {'fa':'نمودار تحریریه MEVERDI','tr':'MEVERDI yayın ekibi grafiği','ar':'رسم بياني من MEVERDI','ru':'График редакции MEVERDI','zh':'MEVERDI 编辑部图表','it':'Grafico della redazione MEVERDI','de':'Diagramm der MEVERDI-Redaktion'}[lang]
    if page == ITALY_PATH:
        translations.update(ITALY_LOCALED[lang])
    translations.update({photo['labels']['en']: photo['labels'][lang] for photo in EDITORIAL_PHOTOS.values()})
    translations['Reference photo'] = PHOTO_CAPTIONS[lang]
    translations['Resized for web'] = {'fa':'تغییر اندازه برای وب','tr':'Web için yeniden boyutlandırıldı','ar':'تغيير الحجم للويب','ru':'Размер изменён для веба','zh':'已调整为网页尺寸','it':'Ridimensionata per il web','de':'Für das Web verkleinert'}[lang]
    if lang in ('ar', 'ru', 'zh', 'it'):
        illustration = {
            'ar': 'رسم توضيحي من MEVERDI', 'ru': 'Иллюстрация редакции MEVERDI',
            'zh': 'MEVERDI 编辑部示意图', 'it': 'Illustrazione editoriale MEVERDI',
        }
        translations['MEVERDI editorial illustration'] = illustration[lang]
    if page in ('/', '/prices/'):
        translations.update(zip(MARKET_ROTATION_KEYS, MARKET_ROTATION_COPY[lang], strict=True))
    translations['Indicative selling rate'] = {'fa': 'نرخ فروش پیشنهادی', 'tr': 'Gösterge satış fiyatı', 'ar': 'سعر البيع الاسترشادي', 'ru': 'Ориентировочная цена продажи', 'zh': '参考销售价', 'it': 'Prezzo indicativo di vendita', 'de': 'Indikativer Verkaufspreis'}[lang]
    from .market_trends import translations as trend_translations
    translations.update(trend_translations(lang))
    if page == '/prices/':
        translations.update(zip(CHINA_PRICE_KEYS, CHINA_PRICE_COPY[lang], strict=True))
        if lang == 'tr':
            from .localized import turkish_price_intro
            from .build import nizip_observation_date
            translations['Pistachio prices'] = f'Antep Fıstığı Fiyatları {nizip_observation_date()[:4]} – Güncel Kg Fiyatı'
            translations['Latest published rates by market. Each list shows its observation date, currency and price basis.'] = turkish_price_intro()
    if page == '/':
        translations.update(VARIETIES.get(lang, {}))
        translations.update(zip((row[0] for row in session), TR_PRODUCTS[lang], strict=True))
        translations.update({'Open shell': t['open'], 'Closed shell': t['closed'], 'Dried unripe pistachios': t['dried']})
    from .events import COPY as EVENT_COPY
    translations['2027 exhibitions']=EVENT_COPY[lang]['2027 exhibitions']
    if page == '/events/':
        translations.update(EVENT_COPY[lang])
    if page == '/markets/':
        translations.update(HARVEST_COPY[lang])
    if page == '/':
        rankings = {
          'fa': ("آلمان", "هند", "پنج واردکننده با بیشترین وزن ثبت‌شده", "فقط کشورهای گزارش‌دهنده"),
          'tr': ("Almanya", "Hindistan", "Bildirilen ağırlığa göre ilk beş ithalatçı", "Yalnızca bildirim yapan ülkeler"),
          'ar': ("ألمانيا", "الهند", "أكبر خمسة مستوردين حسب الوزن المُبلّغ عنه", "البلدان المُبلّغة فقط"),
          'ru': ("Германия", "Индия", "Пять крупнейших импортёров по заявленному весу", "Только страны, подавшие данные"),
          'zh': ("德国", "印度", "按申报重量排名前五的进口国", "仅含已报告数据的国家"),
          'it': ("Germania", "India", "Primi cinque importatori per peso dichiarato", "Solo paesi dichiaranti"),
          'de': ("Deutschland", "Indien", "Die fünf größten Importeure nach gemeldetem Gewicht", "Nur meldende Länder"),
        }
        translations.update(zip(('Germany','India','Top reported imports by weight','Reporting countries only'), rankings[lang], strict=True))
        for key in ('In-shell production','FAO estimate','INC estimate','Asia','China','Iran','Syria','Türkiye'):
            translations[key]=HARVEST_COPY[lang][key]
    # Titles and decks in the original cards remain in the same positions.
    for slug, translation in ed.EDITORIAL[lang].items():
        original=stories[slug]
        for field in ('title','deck'):
            translations[original[field]]=translation[field]
    d=DATE_TEXT[lang]
    for entry in stories.values():
        iso=entry['date']
        day,mon,year=date(iso).split(' ')
        mi=('Dec','Nov','Oct','Sep','Aug','Jul','May').index(mon) if mon in ('Dec','Nov','Oct','Sep','Aug','Jul','May') else None
        if mi is not None:
            translations[date(iso)]=f'{year}年{int(iso[5:7])}月{int(day)}日' if lang=='zh' else f'{day} {d[mi]} {year}'
    def link(url):
        if url == 'https://aranikco.com/products/' and lang in ('ar', 'de'):
            return f'https://aranikco.com/{lang}/products/'
        if not url.startswith('/') or url.startswith('//'):
            return None
        parsed=urlsplit(url)
        if not ed.available(lang,parsed.path):
            return None
        return localized_url(lang,parsed.path)+(('?' + parsed.query) if parsed.query else '')+(('#'+parsed.fragment) if parsed.fragment else '')

    body=pages[page]
    if lang not in BUYER_GUIDE_UI:
        if page=='/prices/':
            body=re.sub(r'<!--buyer-links-start-->.*?<!--buyer-links-end-->','',body,flags=re.S)
        if page=='/articles/':
            body=re.sub(r'<div data-item data-buying-guide\b.*?</a></div>','',body,flags=re.S)
    parts=page.strip('/').split('/')
    article=len(parts)==2 and parts[0] in ('news','articles')
    tag=LANG_TAG.get(lang,lang)
    rtl=lang in ('fa','ar')
    direction='rtl' if rtl else 'ltr'
    if article:
        row=ed.EDITORIAL[lang][parts[1]]
        translated=''.join('<h2>'+html.escape(line[2:])+'</h2>' if line.startswith('# ') else '<p>'+html.escape(line)+'</p>' for line in row['copy'].splitlines() if line.strip())
        localized_caption, original_caption = ed.UI[lang][2:4]
        if parts[1] in ('eu-bulk-pistachio-import-requirements', 'compare-pistachio-export-grades', 'organic-pistachio-lot-traceability'):
            if lang == 'it':
                localized_caption, original_caption = 'Guida in italiano', 'Versione inglese'
            elif lang == 'de':
                localized_caption, original_caption = 'Deutscher Leitfaden', 'Englische Fassung'
        localized_link=f'<p class="details">{html.escape(localized_caption)} · <a href="{page}" data-original hreflang="en">{html.escape(original_caption)}</a></p>'
        body,n=re.subn(r'<div class="prose">.*?</div>',lambda m:localized_link+'<div class="prose">'+translated+'</div>',body,count=1, flags=re.S)
        assert n==1,page
    if page == '/prices/' or page in PRICE_KEYS_BY_PATH:
        keys = None if page == '/prices/' else (PRICE_KEYS_BY_PATH[page],)
        localized=price_tables(lang,t,keys=keys)
        for id in keys or ('nizip','spain','greece','iran'):
            pattern=rf'<section class="datablock" id="{id}">.*?</section>'
            source=re.search(pattern,localized,re.S)
            assert source is not None,id
            body,n=re.subn(pattern,lambda m:source.group(),body,count=1,flags=re.S)
            assert n==1,id
    body=body.replace('<!--published-updates-->',str(extra_publications(page)))
    path=localized_url(lang,page)
    def fix_structured(m):
        schema=json.loads(m.group(1)); schema['inLanguage']=tag; schema['url']=settings.SITE_URL+path
        for k in ('name','description','headline'):
            if k in schema:
                schema[k]=translations.get(schema[k],schema[k])
        return '<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    body=re.sub(r'<script type="application/ld\+json">(.*?)</script>',fix_structured,body,flags=re.S)
    def replace_title(m):
        raw=html.unescape(m.group(1))
        name=raw.removesuffix(' | MEVERDI')
        return f'<title>{html.escape(translations.get(name,name))} | MEVERDI</title>'
    body=re.sub(r'<title>(.*?)</title>',replace_title,body,count=1,flags=re.S)
    parser=PageTranslator(translations,link)
    parser.feed(body);parser.close()
    body=''.join(parser.result)
    from .home_calendar import masthead_date_markup
    body=body.replace('<!--masthead-date-->',masthead_date_markup(lang))
    if page == '/':
        from .home_calendar import render_home_calendar
        body=body.replace('<!--home-calendar-->',render_home_calendar(request,lang))
    head=f'<link rel="canonical" href="{html.escape(settings.SITE_URL+path,quote=True)}">'
    if settings.PUBLIC_INDEXING:
        head+=alternates(settings.SITE_URL,page)
    else:
        head+='<meta name="robots" content="noindex,nofollow">'
    if rtl:
        head+='<style>html[dir=rtl] body,html[dir=rtl] h1,html[dir=rtl] h2,html[dir=rtl] h3{font-family:Vazirmatn,system-ui,sans-serif;letter-spacing:normal}html[dir=rtl] th,html[dir=rtl] td{text-align:start}html[dir=rtl] td bdi{unicode-bidi:isolate}html[dir=rtl] .credits,html[dir=rtl] .blurb,html[dir=rtl] .details{text-align:start}</style>'
    localized_index=[]
    for title,url,kind,labels,desc in index:
        if lang not in BUYER_GUIDE_UI and url.strip('/').split('/')[-1] in BUYER_GUIDE_SOURCES:
            continue
        localized_index.append([translations.get(title,title), link(url) or url,translations.get(kind,kind),labels,translations.get(desc,desc)])
    runtime={'messages':{x:translations[x] for x in ('No results. Try a country, market or product.','Explore the edition','result','results','Link copied','Page link','Enter a valid price of zero or more.')}, 'index':localized_index,
             'defaults':[localized_url(lang,'/'+k+'/') if ed.available(lang,'/'+k+'/') else '/'+k+'/' for k in ('news','articles','trade','markets','products')]}
    head+='<script type="application/json" id="locale-interface">'+json.dumps(runtime,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    body=body.replace('<html lang="en">',f'<html lang="{tag}" dir="{direction}">',1)
    body=body.replace('<!--page-headers-->',head).replace('<!--language-picker-->',language_picker(lang,page))
    from .social import edition_social
    body=body.replace('<!--social-meta-->',edition_social(page,path,translations))
    from market.newsletter import form_markup
    if page in ('/', '/prices/'):
        place = 'home' if page == '/' else 'prices'
        if page == '/':
            body = body.replace('<!--newsletter-home-top-->', form_markup(request, lang, place, top=True))
            body = body.replace('<!--newsletter-home-->', form_markup(request, lang, place, anchor='newsletter-footer'))
        else:
            body = body.replace('<!--newsletter-prices-->', form_markup(request, lang, place))

    if page in ('/prices/', '/prices/nizip/'):
        from .turkey_dashboard import panel, latest_weekly_url
        from market.price_alerts import form_markup as alert_form
        if page == '/prices/':
            body=body.replace('<!--turkey-compare-summary-->',panel(lang,summary=True,weekly_url=latest_weekly_url()))
            body=body.replace('<!--price-alert-prices-->',alert_form(request,lang))
        else:
            body=body.replace('<!--turkey-compare-full-->',panel(lang,weekly_url=latest_weekly_url()))
            body=body.replace('<!--price-alert-nizip-->',alert_form(request,lang,'nizip'))
    response = HttpResponse(body,headers={'Content-Language':tag})
    if page in ('/', '/prices/', '/prices/nizip/'):
        add_never_cache_headers(response)
    return response

