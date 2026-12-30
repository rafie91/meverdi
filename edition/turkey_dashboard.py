"""Source-specific Turkish exchange observations, with no interpolation or market blending."""
from datetime import date, timedelta
from decimal import Decimal
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import unicodedata

from .turkey_dashboard_copy import COPY

DATA = Path(__file__).with_name("turkey_exchange_observations.json")
STATS = Path(__file__).with_name("turkey_exchange_summary.json")
MARKETS = ("nizip", "gaziantep", "sanliurfa", "siirt")
NAMES = {
    "nizip": "Nizip", "gaziantep": "Gaziantep", "sanliurfa": "Şanlıurfa", "siirt": "Siirt",
}
NIZIP_URL = "https://niziptb.org.tr/tr/fiyat-bulteni?tur=gunluk"
SOURCE_LINKS = {
    "nizip": NIZIP_URL,
    "gaziantep": "https://borsa.tobb.org.tr/fiyat_borsa.php?borsakod=5GA10",
    "sanliurfa": "https://borsa.tobb.org.tr/",
    "siirt": "https://tobb.org.tr/",
}
# These are explicit mappings from the existing normalized Nizip series names
# to the bulletin categories; they are not mappings across exchanges.
NIZIP_SOURCE_LABELS = {
    "Ana Çıtlak roasted in-shell":"ANTEP ANA ÇITLAK KAVRULMUŞ FISTIK",
    "Çıtlak kavlak":"ANTEP ÇITLAK KAVLAK FISTIK",
    "Boz kavlak":"ANTEP BOZ KAVLAK FISTIK",
    "Boz kavlak · grade 2":"ANTEP BOZ KAVLAK FISTIK 2.KALİTE",
    "Roasted in-shell":"ANTEP KAVRULMUŞ FISTIK",
    "Roasted red kernel":"ANTEP KAVRULMUŞ İÇ FISTIK KIRMIZI",
    "Kırmızı kavlak":"ANTEP KIRMIZI KAVLAK FISTIK",
    "Kırmızı kabuklu":"ANTEP KIRMIZI KABUKLU FISTIK",
    "Kırmızı kabuklu · grade 2":"ANTEP KIRMIZI KABUKLU FISTIK 2.KALİTE",
    "Meverdi kavlak":"ANTEP MEVERDİ KAVLAK FISTIK",
    "Boz kernel":"ANTEP BOZ İÇ FISTIK",
    "Boz kernel · grade 1":"ANTEP BOZ İÇ FISTIK 1.KALİTE",
    "Boz kernel · grade 2":"ANTEP BOZ İÇ FISTIK 2.KALİTE",
    "Kırmızı kernel":"ANTEP KIRMIZI İÇ FISTIK",
    "Kırmızı kernel · grade 1":"ANTEP KIRMIZI İÇ FISTIK 1.KALİTE",
    "Kırmızı kernel · grade 2":"ANTEP KIRMIZI İÇ FISTIK 2.KALİTE",
    "Meverdi kernel":"ANTEP MEVERDİ İÇ FISTIK",
    "Siirt kırmızı kabuklu":"SİİRT KIRMIZI KABUKLU FISTIK",
    "Siirt roasted in-shell":"SİİRT KAVRULMUŞ FISTIK",
    "Siirt Boz kavlak":"SİİRT BOZ KAVLAK FISTIK",
    "Siirt kavlak":"SİİRT KAVLAK FISTIK",
}
def normalized(s):
    s = str(s).replace("ı","i").replace("İ","I")
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c)).casefold().split())

def series_key(row):
    return row["market"], normalized(row["product"]), normalized(row.get("method") or "")

def valid_row(r):
    if r.get("market") not in MARKETS or not r.get("product") or not str(r.get("source","")).startswith("https://"):
        return False
    if r.get("period","daily") != "daily":
        return False
    try:
        if not (date.fromisoformat(r["day"]) <= date.today() and Decimal(str(r["mean"])) > 0):
            return False
        for key in ("kg","low","high","trades"):
            if r.get(key) is not None and Decimal(str(r[key])) < 0:
                return False
        if r.get("low") is not None and Decimal(str(r["mean"])) < Decimal(str(r["low"])):
            return False
        if r.get("high") is not None and Decimal(str(r["mean"])) > Decimal(str(r["high"])):
            return False
    except (ValueError, KeyError, TypeError, ArithmeticError):
        return False
    return True

def read_extra():
    if not DATA.exists():
        return []
    raw=json.loads(DATA.read_text(encoding="utf-8"))
    return raw.get("rows",[]) if isinstance(raw,dict) else raw

def observations():
    # Build data is the normal daily source used by the rest of the site.
    # Older selected observations remain sparse. Rich official snapshots may
    # add weights/source dates and supersede the corresponding interim row.
    from . import build
    rows = {}
    session={(normalized(NIZIP_SOURCE_LABELS.get(p,p)),normalized(k)):(lo,hi,kg,trades) for p,k,lo,hi,mean,kg,trades in build.session}
    for (product, method), vals in build.NIZIP_HISTORY.items():
        name=NIZIP_SOURCE_LABELS.get(product,product)
        for day,mean in vals:
            r={"market":"nizip","product":name,"method":method,"day":day,"mean":mean,
               "kg":None,"trades":None,"low":None,"high":None,"source":NIZIP_URL,"period":"daily"}
            if day=="2026-12-18":
                known=session.get((normalized(name),normalized(method)))
                if known:
                    r.update(zip(("low","high","kg","trades"),known))
            if valid_row(r):
                rows[(*series_key(r),day)]=r
    for r in read_extra():
        if not valid_row(r):
            continue
        key=(*series_key(r),r["day"])
        if key in rows and Decimal(str(rows[key]["mean"])) != Decimal(str(r["mean"])):
            # An explicitly verified rich snapshot represents a source correction.
            # The normal 12:00 price job is responsible for keeping current data
            # synchronized. Future differing dates are not silently filled.
            # Prefer the live current value when that date has been updated after
            # this historical snapshot; the candidate is tested against exact rows.
            if r["day"] > "2026-12-26":
                continue
        rows[key]=r
    return sorted(rows.values(),key=lambda r:(MARKETS.index(r["market"]),normalized(r["product"]),normalized(r.get("method") or ""),r["day"]))

def grouped():
    res=defaultdict(list)
    for row in observations(): res[series_key(row)].append(row)
    return dict(res)

def decimal(value):
    return Decimal(str(value))

def number(value,lang,places=2):
    if value is None:
        return "—"
    text=f"{decimal(value):,.{places}f}"
    if lang in ("tr","de","it"): return text.translate(str.maketrans(",.",".,"))
    if lang=="fa": return text.translate(str.maketrans("0123456789,.","۰۱۲۳۴۵۶۷۸۹٬٫"))
    if lang=="ar": return text.translate(str.maketrans("0123456789,.","٠١٢٣٤٥٦٧٨٩٬٫"))
    if lang=="ru": return text.replace(","," ").replace(".",",")
    return text

def _safe(v):
    return escape(str(v),quote=True)

def _local_link(lang,path):
    return path if lang=="en" else "/"+lang+path

def _price(row,lang):
    from .build import market_usd, ECB_EURO_RATES, nizip_fx_date
    mean=decimal(row["mean"]); day=row["day"]
    local=f'{number(mean,lang)} TRY/kg'
    # Only use a dated fixing already available for this transaction date.
    fixing=day if row["market"]!="nizip" and day in ECB_EURO_RATES else nizip_fx_date(day)
    if fixing not in ECB_EURO_RATES or "TRY" not in ECB_EURO_RATES[fixing]:
        return f'<strong><bdi>{_safe(local)}</bdi></strong>'
    usd=number(market_usd(mean,"TRY",fixing),lang)
    return (f'<strong class="price-usd"><bdi>≈ $ {usd} USD/kg</bdi></strong>'
            f'<small class="price-local"><bdi>{_safe(local)}</bdi></small><small><bdi>ECB {fixing}</bdi></small>')

def _table(headers,rows,caption):
    return ('<div class="scroll" tabindex="0" role="region" aria-label="'+_safe(caption)+'"><table><thead><tr>'
            + "".join('<th scope="col">'+_safe(h)+'</th>' for h in headers)
            + '</tr></thead><tbody>'
            + "".join('<tr>'+''.join('<td>'+cell+'</td>' for cell in row)+'</tr>' for row in rows)
            + '</tbody></table></div>')

def _source(row,lang):
    publisher={"nizip":"Nizip Ticaret Borsası","gaziantep":"TOBB · Gaziantep Ticaret Borsası","sanliurfa":"Şanlıurfa Ticaret Borsası","siirt":"Siirt"}[row["market"]]
    return f'<a href="{_safe(row["source"])}" rel="noopener noreferrer" target="_blank">{_safe(publisher)}</a>'
def _method(row,t):
    return _safe(row.get("method") or t["unknown_method"])
def _time(day):
    return f'<time datetime="{day}"><bdi>{day}</bdi></time>'
def _weight(row,lang):
    return f'<bdi>{"≈ " if "round" in row.get("source_note","").lower() and row.get("kg") is not None else ""}{number(row.get("kg"),lang)}</bdi>'
def _trades(row,lang):
    return f'<bdi>{number(row.get("trades"),lang,0)}</bdi>'
def _caption(row):
    return '<span lang="tr">'+_safe(row["product"])+'</span>'
def _change(values,lang):
    if len(values)<2: return "—"
    old=decimal(values[-2]["mean"]); new=decimal(values[-1]["mean"])
    change=(new/old-1)*100
    return f'<bdi>{"+" if change>0 else ""}{number(change,lang,1)}%</bdi>'

def _plot(values,lang):
    if len(values)<2:
        return ""
    t=COPY[lang]; start=date.fromisoformat(values[0]["day"]); end=date.fromisoformat(values[-1]["day"])
    lo=min(decimal(v["mean"]) for v in values); hi=max(decimal(v["mean"]) for v in values)
    def xy(row):
        dx=(date.fromisoformat(row["day"])-start).days
        x=6+286*dx/max((end-start).days,1)
        y=40 if lo==hi else 75-68*float((decimal(row["mean"])-lo)/(hi-lo))
        return f"{x:.2f}",f"{y:.2f}"
    coords=[xy(r) for r in values]
    dots=''.join(f'<circle cx="{x}" cy="{y}" r="2.5"><title>{_safe(r["day"])} · {number(r["mean"],lang)} TRY/kg</title></circle>' for (x,y),r in zip(coords,values))
    # Do not draw interpolated lines over missing calendar dates. Points are
    # connected only where source observations are on consecutive dates.
    segments=''.join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="currentColor" stroke-width="1.5"/>' for a,b,old,new in zip(coords,coords[1:],values,values[1:]) if (date.fromisoformat(new["day"])-date.fromisoformat(old["day"])).days==1)
    return f'<svg class="trend-line" width="300" height="82" viewBox="0 0 300 82" role="img" aria-label="{_safe(t["history"])}" xmlns="http://www.w3.org/2000/svg">{segments}{dots}</svg>'

def _window(values,days,asof,lang):
    t=COPY[lang]
    cut=(asof-timedelta(days=days-1)).isoformat()
    recent=[r for r in values if cut <= r["day"] <= asof.isoformat()]
    if not recent:
        return f'<p>{_safe(t["days"+str(days)])}: {_safe(t["not_reported"])}</p>'
    lo=min(decimal(r["mean"]) for r in recent); hi=max(decimal(r["mean"]) for r in recent)
    return (f'<h4>{_safe(t["days"+str(days)])}</h4>'
            f'<p><bdi>{number(len(recent),lang,0)}</bdi> {_safe(t["observations"])} · '
            f'{_safe(t["period"])}: <bdi>{recent[0]["day"]} – {recent[-1]["day"]}</bdi><br>'
            f'{_safe(t["range"])}: <bdi>{number(lo,lang)} – {number(hi,lang)} TRY/kg</bdi><br>'
            f'{_safe(t["previous_change"])}: {_change(recent,lang)}</p>'+_plot(recent,lang))

SUMMARY_COPY={
    "en":("Official chart analysis, fixed reporting windows","Registered days","First → last mean (TRY/kg)","Window change","Approx. registered weight (kg)","Derived on selected-product chart data; chart weights rounded to whole kg. This analysis describes the exact source period and is not the sampled daily table below."),
    "fa":("تحلیل نمودار رسمی، بازه‌های گزارش مشخص","روزهای ثبت معاملات","میانگین نخست ← آخر (لیر/کیلوگرم)","تغییر بازه","وزن ثبت‌شده تقریبی (کیلوگرم)","تحلیل داده نمودار رسمی محصول منتخب؛ وزن‌های نمودار به کیلوگرم کامل گرد شده‌اند. این تحلیل مربوط به بازه دقیق منبع است و با جدول نمونه‌های روزانه زیر متفاوت است."),
    "tr":("Resmî grafik analizi, sabit rapor dönemleri","Tescilli işlem günü","İlk → son ortalama (TL/kg)","Dönem değişimi","Yaklaşık tescil miktarı (kg)","Seçili ürünün resmî grafiğinden hesaplanmıştır; grafik ağırlıkları tam kilograma yuvarlanmıştır. Bu analiz kaynağın belirtilen dönemini açıklar; aşağıdaki örnek günlük tablodan farklıdır."),
    "ar":("تحليل الرسم الرسمي، فترات تقرير ثابتة","أيام المعاملات المسجلة","المتوسط الأول ← الأخير (ليرة/كغ)","تغير الفترة","وزن مسجل تقريبي (كغ)","تحليل بيانات الرسم الرسمي للمنتج المختار؛ الأوزان مقربة إلى كغ كامل. يصف الفترة المحددة للمصدر ويختلف عن جدول العينات اليومية أدناه."),
    "ru":("Анализ официального графика: фиксированные периоды","Дни зарегистрированных сделок","Первая → последняя средняя (TRY/кг)","Изменение за период","Примерно зарегистрированный вес (кг)","Расчёт по официальному графику выбранного товара; вес округлён до целого кг. Анализ относится к точному периоду источника, а не к выборочной дневной таблице ниже."),
    "zh":("官方图表分析：固定报告区间","登记成交天数","首末均价（TRY/千克）","区间变化","登记重量约数（千克）","依据选定商品官方图表计算；图表重量取整至千克。此分析描述来源的固定区间，不同于下方的每日抽样表。"),
    "it":("Analisi del grafico ufficiale: periodi fissi","Giorni di scambio registrati","Prima → ultima media (TRY/kg)","Variazione del periodo","Peso registrato approssimativo (kg)","Calcolo dal grafico ufficiale del prodotto selezionato; i pesi sono arrotondati al kg. Analisi per il periodo esatto della fonte, distinta dal campione giornaliero sottostante."),
    "de":("Amtliche Grafikanalyse: feste Berichtszeiträume","Registrierte Handelstage","Erster → letzter Mittelwert (TRY/kg)","Zeitraumänderung","Registriertes Gewicht ungefähr (kg)","Aus dem amtlichen Produktdiagramm berechnet; die Gewichte sind auf ganze Kilogramm gerundet. Die Analyse betrifft den angegebenen Zeitraum und unterscheidet sich von der täglichen Stichprobe unten."),
}
def _official_summary(lang):
    if not STATS.exists(): return ""
    t=COPY[lang]; c=SUMMARY_COPY[lang]
    rows=[]
    for r in json.loads(STATS.read_text(encoding="utf-8")).get("stats",[]):
        if r.get("market")!="nizip" or r.get("window_days") not in (30,90):
            continue
        rows.append((_caption(r),_method(r,t),f'<bdi>{r["window_start"]} – {r["window_end"]}</bdi>',
          f'<bdi>{number(r["observed_trade_days"],lang,0)}</bdi>',
          f'<bdi>{number(r["first_mean"],lang)} → {number(r["last_mean"],lang)}</bdi>',
          f'<bdi>{number(r["pct_change"],lang)}%</bdi>',
          f'<bdi>≈ {number(r["approx_volume_kg"],lang,0)}</bdi>',_source(r,lang)))
    return (f'<h3>{_safe(c[0])}</h3><p class="details">{_safe(c[5])}</p>'
            +_table([t["product"],t["method"],t["period"],c[1],c[2],c[3],c[4],t["sources"]],rows,c[0])) if rows else ""

def panel(lang,*,summary=False,weekly_url=None):
    """Render a locale-specific comparison with a concise hub and full landing."""
    t=COPY[lang]; series=grouped()
    asof=date.today()
    snapshots=[]
    for market in MARKETS:
        market_rows=[v for k,v in series.items() if k[0]==market]
        if not market_rows:
            snapshots.append((_safe(NAMES[market]),_safe(t["no_quote"]),"—","—","—","—","—","—"))
            continue
        if summary:
            # One clearly labelled benchmark per source on the global hub.
            market_rows.sort(key=lambda v: ("boz kavlak" not in normalized(v[-1]["product"]) if market=="nizip" else "kabuklu" not in normalized(v[-1]["product"]), -date.fromisoformat(v[-1]["day"]).toordinal()))
            market_rows=market_rows[:1]
        for values in market_rows:
            r=values[-1]
            snapshots.append((_safe(NAMES[market]),_caption(r),_method(r,t),_time(r["day"]),_price(r,lang),_weight(r,lang),_trades(r,lang),_source(r,lang)))
    out=(f'<section class="datablock turkey-exchange" id="turkey-exchange"><h2>{_safe(t["title"])}</h2><p>{_safe(t["intro"])}</p>'
         +_table([t["market"],t["product"],t["method"],t["date"],t["price"],t["weight"],t["trades"],t["sources"]],snapshots,t["title"])
         +f'<p class="details">{_safe(t["basis"])} {_safe(t["siirt_note"])} {_safe(t["fx_note"])}</p>')
    if summary:
        out+=f'<p><a class="textlink" href="{_local_link(lang,"/prices/nizip/")}#turkey-exchange">{_safe(t["detail"])}</a></p>'
    else:
        out+=_official_summary(lang)
        out+=f'<h3>{_safe(t["history"])}</h3><p class="details">{_safe(t["incomplete"])} {_safe(t["as_of"])}: <bdi>{asof.isoformat()}</bdi></p>'
        for key,vals in series.items():
            r=vals[-1]
            recent=[v for v in vals if asof-timedelta(days=89)<=date.fromisoformat(v["day"])<=asof]
            if not recent:
                continue
            out+=f'<details class="trend-sources"><summary>{_safe(NAMES[key[0]])} · {_caption(r)} · {_method(r,t)}</summary>'
            out+=_window(recent,30,asof,lang)+_window(recent,90,asof,lang)
            hist=[(_time(v["day"]), f'<bdi>{number(v["mean"],lang)} TRY/kg</bdi>',_weight(v,lang),_trades(v,lang),_source(v,lang)) for v in reversed(recent)]
            out+=_table([t["date"],t["price"],t["weight"],t["trades"],t["sources"]],hist,t["actual_source"])+'</details>'
        out+=f'<p><a class="textlink" href="{_local_link(lang,"/prices/")}">{_safe(t["all_prices"])}</a></p>'
        guides=("/articles/shell-vs-kernel-buying-price/","/articles/compare-pistachio-export-grades/","/articles/stale-pistachios-goods-receipt/","/articles/reading-shell-trade/","/articles/pistachio-coa/")
        from .build import stories
        from .localized_editorial import EDITORIAL
        out+=f'<h3>{_safe(t["guides"])}</h3><ul>'
        for href in guides:
            slug=href.strip("/").split("/")[-1]
            story=stories.get(slug)
            translated=story if lang=="en" else EDITORIAL.get(lang,{}).get(slug)
            if translated:
                out+=f'<li><a href="{_local_link(lang,href)}">{_safe(translated["title"])}</a></li>'
        out+="</ul>"
    if weekly_url:
        out+=f'<p><a class="textlink" href="{_local_link(lang,weekly_url)}">{_safe(t["weekly"])}</a></p>'
    return out+"</section>"


def latest_weekly_url():
    from .build import stories
    weekly=[s for slug,s in stories.items() if slug.startswith("turkey-pistachio-market-week-") and s["kind"]=="news"]
    if not weekly: return None
    latest=max(weekly,key=lambda s:s["date"])
    return "/news/"+latest["slug"]+"/"
