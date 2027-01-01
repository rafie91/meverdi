"""Comparable, dated local-price histories. Never interpolate missing quotes."""
from datetime import date
from decimal import Decimal
from html import escape

# User-supplied announced domestic rates as published on the two dates. Ranges
# were intentionally excluded: a band and a point cannot be compared exactly.
IRAN_ARCHIVE = {
    ('Fandoghi','Open shell','28–30'): (3400000,3450000),
    ('Fandoghi','Open shell','30–32'): (3370000,3400000),
    ('Fandoghi','Closed shell','30–32'): (3100000,3150000),
    ('Akbari','Closed shell','20–22'): (3300000,3250000),
    ('Akbari','Closed shell','22–24'): (3250000,3200000),
    ('Ahmad Aghaei','Closed shell','24–26'): (3200000,3250000),
    ('Ahmad Aghaei','Closed shell','26–28'): (3150000,3200000),
    ('Kaleh Ghouchi','Closed shell','22–24'): (3150000,3200000),
}
# Prior purchase rates remain archived separately from indicative sales.
IRAN_PURCHASE_DEC20 = {('Fandoghi', 'Open shell', '28–30'): 3450000, ('Fandoghi', 'Open shell', '30–32'): 3400000, ('Fandoghi', 'Open shell', '32–34'): 3350000, ('Fandoghi', 'Closed shell', '30–32'): 3150000, ('Akbari', 'Open shell', '20–22'): 3700000, ('Akbari', 'Open shell', '22–24'): 3600000, ('Akbari', 'Closed shell', '20–22'): 3250000, ('Akbari', 'Closed shell', '22–24'): 3200000, ('Ahmad Aghaei', 'Open shell', '24–26'): 3500000, ('Ahmad Aghaei', 'Open shell', '26–28'): 3450000, ('Ahmad Aghaei', 'Closed shell', '24–26'): 3250000, ('Ahmad Aghaei', 'Closed shell', '26–28'): 3200000, ('Kaleh Ghouchi', 'Open shell', '22–24'): 3500000, ('Kaleh Ghouchi', 'Open shell', '24–26'): 3450000, ('Kaleh Ghouchi', 'Closed shell', '22–24'): 3200000, ('Dried unripe pistachios', 'Kaldar', '10–20%'): 6700000, ('Dried unripe pistachios', 'Kaldar', '20–30%'): 6600000, ('Dried unripe pistachios', 'Kaldar', '30–40%'): 6500000}
IRAN_SELL_ARCHIVE = {('Fandoghi', 'Open shell', '28–30'): (('2026-12-26', 3740000),), ('Fandoghi', 'Open shell', '30–32'): (('2026-12-26', 3696000),), ('Fandoghi', 'Open shell', '32–34'): (('2026-12-26', 3685000),), ('Fandoghi', 'Closed shell', '30–32'): (('2026-12-26', 3382500),), ('Akbari', 'Open shell', '20–22'): (('2026-12-26', 4070000),), ('Akbari', 'Open shell', '22–24'): (('2026-12-26', 3932500),), ('Akbari', 'Closed shell', '20–22'): (('2026-12-26', 3547500),), ('Akbari', 'Closed shell', '22–24'): (('2026-12-26', 3492500),), ('Ahmad Aghaei', 'Open shell', '24–26'): (('2026-12-26', 3822500),), ('Ahmad Aghaei', 'Open shell', '26–28'): (('2026-12-26', 3753750),), ('Ahmad Aghaei', 'Closed shell', '24–26'): (('2026-12-26', 3492500),), ('Ahmad Aghaei', 'Closed shell', '26–28'): (('2026-12-26', 3437500),), ('Kaleh Ghouchi', 'Open shell', '22–24'): (('2026-12-26', 3808750),), ('Kaleh Ghouchi', 'Open shell', '24–26'): (('2026-12-26', 3740000),), ('Kaleh Ghouchi', 'Closed shell', '22–24'): (('2026-12-26', 3437500),), ('Dried unripe pistachios', 'Kaldar', '10–20%'): (('2026-12-26', 7590000),), ('Dried unripe pistachios', 'Kaldar', '20–30%'): (('2026-12-26', 7260000),), ('Dried unripe pistachios', 'Kaldar', '30–40%'): (('2026-12-26', 6985000),)}
US_ARCHIVE = {
    ('Chicago wholesale · USDA',('Roasted & salted · California',)): ('143.75',25),
    ('Boston wholesale · USDA',('California · 1-lb packs',)): ('225.00',24),
}
IT_ARCHIVE = {
    ('Origin quote · ISMEA',('Catania · Grade 1',)): '14.00',
    ('Rome wholesale · CAR',('California · 18–20',)): '16.00',
    ('Rome wholesale · CAR',('California · Shelled',)): '30.00',
}
TREND_LABELS = {
 'fa': ('تغییر نسبت به نرخ قبلی هم‌نوع','روند قیمت هم‌نوع','روند بورس نیزیپ','Boz kavlak · HMS','منابع روند','نرخ قبلی قابل مقایسه نیست','قیمت محلی هر کیلو','عضویت ایمیلی'),
 'tr': ('Önceki karşılaştırılabilir fiyata göre','Karşılaştırılabilir fiyat trendi','Nizip fiyat trendi','Boz kavlak · HMS','Trend kaynakları','Karşılaştırılabilir önceki fiyat yok','Yerel kg fiyatı','E-posta aboneliği'),
 'ar': ('مقارنة بالسعر السابق المماثل','اتجاه السعر المماثل','اتجاه أسعار نيزيب','Boz kavlak · HMS','مصادر الاتجاه','لا يوجد سعر سابق قابل للمقارنة','السعر المحلي للكيلوغرام','اشتراك البريد الإلكتروني'),
 'ru': ('К предыдущей сопоставимой цене','Динамика сопоставимых цен','Динамика цен Низипа','Boz kavlak · HMS','Источники динамики','Нет сопоставимой предыдущей цены','Местная цена за кг','Подписка по почте'),
 'zh': ('较上次可比报价','可比价格走势','尼济普价格走势','Boz kavlak · HMS','走势来源','暂无可比历史报价','当地每公斤价格','邮件订阅'),
 'it': ('Rispetto alla quotazione comparabile precedente','Andamento dei prezzi comparabili','Andamento dei prezzi di Nizip','Boz kavlak · HMS','Fonti dell’andamento','Nessuna quotazione precedente comparabile','Prezzo locale per kg','Iscrizione via email'),
 'de': ('Zur vorherigen vergleichbaren Notierung','Vergleichbarer Preisverlauf','Preisentwicklung in Nizip','Boz kavlak · HMS','Quellen zum Preisverlauf','Keine vergleichbare vorherige Notierung','Lokaler Kilopreis','E-Mail-Abonnement'),
}
TREND_KEYS=('vs previous comparable quote','Comparable price trend','Nizip price trend','Boz kavlak · HMS','Trend sources','No comparable previous quote','Local price per kg','Email updates')
def translations(lang):
    return dict(zip(TREND_KEYS,TREND_LABELS[lang],strict=True))

def series_for(key, quote):
    # Local values are retained in the source currency; FX moves do not masquerade
    # as a commodity-price change. Historical markets and grades never mix.
    from . import build
    _, _, day, basis, grade, original = quote
    points = {}
    currency = {'ir':'TMN','tr':'TRY','us':'USD','it':'EUR'}[key]
    if key == 'tr':
        points.update(build.NIZIP_HISTORY.get(tuple(grade), ()))
    elif key == 'ir':
        old = IRAN_ARCHIVE.get(tuple(grade))
        if old and basis == 'Announced rate':
            points.update(zip(('2026-12-16','2026-12-20'), old))
        if basis == 'Announced rate':
            prior = IRAN_PURCHASE_DEC20.get(tuple(grade))
            if prior is not None:
                points['2026-12-20'] = prior
        if basis == 'Indicative selling rate':
            points.update(IRAN_SELL_ARCHIVE.get(tuple(grade), ()))
        for variety, form, size, raw in build.IRAN_ROWS:
            k = ('Dried unripe pistachios' if form == 'Kaldar' else variety, form, size)
            if k == tuple(grade) and '–' not in raw:
                points[day] = raw.replace(',','')
    elif key == 'us' and (basis,tuple(grade)) in US_ARCHIVE:
        amount, pounds = US_ARCHIVE[(basis,tuple(grade))]
        divisor = Decimal(pounds)*Decimal('0.45359237')
        # 18, 22, 23, 29, 30 and 31 Dec USDA reports for the same pack and description.
        points.update((d, Decimal(amount)/divisor) for d in ('2026-12-18','2026-12-22','2026-12-23','2026-12-29','2026-12-30','2026-12-31'))
        import re
        m=re.fullmatch(r'\$([0-9.]+) / (25|24) lb',original)
        if m and int(m.group(2))==pounds:
            points[day] = Decimal(m.group(1))/divisor
    elif key == 'it' and (basis,tuple(grade)) in IT_ARCHIVE:
        points.update((d,IT_ARCHIVE[(basis,tuple(grade))]) for d in ('2026-12-10','2026-12-17'))
        import re
        m=re.fullmatch(r'€([0-9.]+)/kg',original)
        if m:
            points[day]=m.group(1)
    # Only observations no later than the date on this card; the last point must
    # be the date and comparable grade currently displayed.
    rows=sorted((d,Decimal(str(v))) for d,v in points.items() if d<=day)
    return currency, rows if rows and rows[-1][0]==day else []

def sparkline(rows, currency, *, featured=False):
    if len(rows)<2 or rows[-2][1]<=0:
        return '<small class="trend-missing">No comparable previous quote</small>'
    previous, current=rows[-2], rows[-1]
    delta=((current[1]/previous[1]-1)*100).quantize(Decimal('0.1'))
    tone='up' if delta>0 else ('down' if delta<0 else 'flat')
    change=f'{delta:+.1f}%' if delta else '0.0%'
    width,height=(300,95) if featured else (112,32)
    pad=6 if featured else 4
    first=date.fromisoformat(rows[0][0]); last=date.fromisoformat(rows[-1][0])
    span=max(1,(last-first).days); lo=min(v for _,v in rows); hi=max(v for _,v in rows)
    def xy(d,v):
        x=pad+(width-2*pad)*(date.fromisoformat(d)-first).days/span
        y=height/2 if hi==lo else height-pad-(height-2*pad)*float((v-lo)/(hi-lo))
        return f'{x:.2f}',f'{y:.2f}'
    coords=[xy(d,v) for d,v in rows]
    values=' '.join(','.join(p) for p in coords)
    dots=''.join(f'<circle cx="{x}" cy="{y}" r="{3 if featured else 2}"><title>{escape(d)} · {v:,.2f} {currency}/kg</title></circle>' for (d,v),(x,y) in zip(rows,coords))
    detail=escape(' · '.join(f'{d}: {v:,.2f} {currency}/kg' for d,v in rows))
    return (f'<span class="market-trend {tone}"><span class="trend-change"><bdi>{change} {currency}</bdi></span>'
            f'<svg class="trend-line" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Comparable price trend" xmlns="http://www.w3.org/2000/svg"><title>{detail}</title><polyline points="{values}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>{dots}</svg>'
            f'<small><span>vs previous comparable quote</span> <bdi>{previous[0]}</bdi></small></span>')

def source_links():
    sources=[
        ('Nizip Commodity Exchange','https://niziptb.org.tr/tr/fiyat-bulteni?tur=gunluk'),
        ('Iran announced rates','/prices/iran/'),
        ('USDA · Chicago · 22 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2293/2026-12-22/1373642/ams_2293_01703.pdf'),
        ('USDA · Boston · 22 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2288/2026-12-22/1373629/ams_2288_01707.pdf'),
        ('USDA · Chicago · 23 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2293/2026-12-23/1373882/ams_2293_01704.pdf'),
        ('USDA · Boston · 23 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2288/2026-12-23/1373887/ams_2288_01708.pdf'),
        ('USDA · Chicago · 29 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2293/2026-12-29/1374495/ams_2293_01706.pdf'),
        ('USDA · Boston · 29 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2288/2026-12-29/1374506/ams_2288_01710.pdf'),
        ('USDA · Chicago · 30 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2293/2026-12-30/1374732/ams_2293_01707.pdf'),
        ('USDA · Boston · 30 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2288/2026-12-30/1374737/ams_2288_01711.pdf'),
        ('USDA · Chicago · 31 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2293/2026-12-31/1374987/ams_2293_01708.pdf'),
        ('USDA · Boston · 31 Dec','https://mymarketnews.ams.usda.gov/filerepo/sites/default/files/2288/2026-12-31/1374995/ams_2288_01712.pdf'),
        ('ISMEA · Catania · 10 Dec','https://www.ismeamercati.it/flex/cm/pages/ServeBLOB.php/L/IT/IDPagina/439/ISUQC7/11/DT7/1793574000/ISUQC8/185/DT8/1796857200'),
        ('CAR · Rome · 10 Dec','https://agroalimroma.it/wp-content/uploads/2026/12/O.10.12.2026.pdf#page=5'),
    ]
    return '<details class="trend-sources"><summary>Trend sources</summary>'+ ' · '.join(f'<a href="{escape(url,quote=True)}">{escape(name)}</a>' for name,url in sources)+'</details>'

def feature_markup():
    from .build import market_rotation
    quote=next(q for q in market_rotation()['tr'] if q[4]==('Boz kavlak','HMS'))
    currency,rows=series_for('tr',quote)
    return ('<section class="feature-trend" aria-labelledby="feature-trend-title"><div class="sectionhead">'
            '<h2 id="feature-trend-title">Nizip price trend</h2><a href="/prices/#nizip">All prices</a></div>'
            '<p class="feature-trend-product"><b>Boz kavlak · HMS</b> <span>Local price per kg</span></p>'
            f'<p class="feature-trend-value"><bdi>{rows[-1][1]:,.2f} TRY/kg</bdi> <small>{rows[-1][0]}</small></p>'
            +sparkline(rows,currency,featured=True)+f'<p class="trend-dates"><bdi>{rows[0][0]}</bdi><bdi>{rows[-1][0]}</bdi></p>'
            '<p class="small"><a href="https://niziptb.org.tr/tr/fiyat-bulteni?tur=gunluk">Nizip Commodity Exchange</a> · <a href="/news/nizip-boz-prices-24-december-2026/">Read the Nizip session report</a></p></section>')

def price_trend_cell(key, quote):
    currency,rows=series_for(key,quote)
    return '<div class="price-trend-cell">'+sparkline(rows,currency)+'</div>'
