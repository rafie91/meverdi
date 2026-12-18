"""Strict daily bulletin parsers. Keep original grade and sale type; fail closed."""
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from html.parser import HTMLParser
from urllib.parse import urlencode

BASE_URLS={"gaziantep":"https://www.gtb.org.tr/gunluk-bulten",
           "nizip":"https://www.niziptb.org.tr/tr/en/fiyat-bulteni"}

def bulletin_url(source, day):
    params={"tarih":day.isoformat()} if source=="gaziantep" else {"tur":"gunluk","g":day.isoformat()}
    return BASE_URLS[source]+"?"+urlencode(params)

@dataclass(frozen=True)
class TradeRow:
    product: str
    sale_type: str
    low: Decimal
    high: Decimal
    average: Decimal
    volume: Decimal
    amount: Decimal
    count: int
    original: tuple

class BulletinParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables=[]; self.table=None; self.row=None; self.cell=None
        self.title_parts=[]; self.in_title=False; self.date_values=[]; self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=="title": self.in_title=True
        if tag=="input":
            a=dict(attrs)
            if a.get("name")=="g" and a.get("value"): self.date_values.append(a["value"])
        if tag=="table": self.table=[]; self.tables.append(self.table)
        if tag=="tr" and self.table is not None: self.row=[]; self.table.append(self.row)
        if tag in ("td","th") and self.row is not None: self.cell=[]
    def handle_data(self,data):
        if self.in_title: self.title_parts.append(data)
        self.text.append(data)
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
        if tag in ("td","th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join(" ".join(self.cell).split())); self.cell=None
        if tag=="tr": self.row=None
        if tag=="table": self.table=None

def tr_number(value):
    s=value.strip()
    if not re.fullmatch(r"[0-9.]+(?:,[0-9]+)?",s): raise ValueError(f"Unexpected Turkish numeric value: {s}")
    return Decimal(s.replace(".","").replace(",","."))

def en_number(value):
    s=value.strip()
    if not re.fullmatch(r"[0-9,]+(?:\.[0-9]+)?",s): raise ValueError(f"Unexpected English numeric value: {s}")
    return Decimal(s.replace(",",""))

def verify_range(low,high,average,volume,amount):
    if not (0 < low <= average <= high and volume > 0 and amount > 0):
        return False
    realized=amount/volume
    # Source may round reported mean; do not infer a scale from price magnitude.
    return abs(average-realized) <= max(Decimal("0.01"), realized*Decimal("0.002"))

def gaziantep_row(row):
    product,lo,hi,av,quantity,unit,total,sale,count,_=row
    if unit!="KG": raise ValueError("Unexpected unit: "+unit)
    volume,amount=tr_number(quantity),tr_number(total)
    prices=tuple(tr_number(v) for v in (lo,hi,av))
    valid=[]
    for scale in (Decimal(1),Decimal(1000)):
        values=tuple(v*scale for v in prices)
        if verify_range(*values,volume,amount): valid.append(values)
    if len(valid)!=1:
        raise ValueError("Cannot establish a unique price scale from amount and volume")
    return TradeRow(product,sale,*valid[0],volume,amount,int(count),tuple(row))

def nizip_row(row):
    product,lo,hi,av,quantity,total,sale,count=row
    match=re.fullmatch(r"([0-9,.]+)\s+KG",quantity,re.I)
    if not match: raise ValueError("Unexpected quantity unit: "+quantity)
    volume=en_number(match.group(1))
    amount=tr_number(total)
    prices=tuple(tr_number(v) for v in (lo,hi,av))
    if not verify_range(*prices,volume,amount): raise ValueError("Amount/volume and prices do not reconcile")
    return TradeRow(product,sale,*prices,volume,amount,int(count),tuple(row))

def parse_bulletin(source, day, html):
    if source not in BASE_URLS: raise ValueError("Unknown exchange")
    parser=BulletinParser(); parser.feed(html)
    if source=="gaziantep":
        marker=day.strftime("%d.%m.%Y")
        if not re.search(re.escape(marker)+r"\s*-\s*Günlük Bülten Endeksi"," ".join(parser.text)):
            raise ValueError("Bulletin date does not match request")
        expected=["Ürün Adı","En Az","En Çok","Ortalama","Miktar","Birim","Satış Tutarı","M.Şekli","Adet","İstatistik"]
        def relevant(r): return len(r)==10 and r[0].upper().startswith("ANTEP FIS")
        parse=gaziantep_row
    else:
        title=" ".join(parser.title_parts)
        english_date=f"{day.strftime('%B')} {day.day}, {day.year}"
        if day.isoformat() not in parser.date_values or english_date not in title:
            raise ValueError("Bulletin date does not match request")
        expected=["Group / Class / Product Type","Minimum Price","Maximum Price","Average Price","Traded Quantity","Transaction Amount","Sale Type","Number of Trades"]
        def relevant(r): return len(r)==8 and "PISTACHIO" in r[0].upper()
        parse=nizip_row
    tables=[t for t in parser.tables if t and t[0]==expected]
    if not tables: raise ValueError("Expected bulletin table headings absent")
    records=[]; failures=[]
    for table in tables:
        for row in table[1:]:
            if relevant(row):
                try:
                    record=parse(row)
                    if record.count<=0: raise ValueError("Trade count not positive")
                    records.append(record)
                except (ValueError,ArithmeticError) as exc:
                    failures.append(f"{row[0]} ({row[-3] if source=='gaziantep' else row[-2]}): {exc}")
    if failures: raise ValueError("Rejected bulletin: "+"; ".join(failures))
    keys=[(r.product,r.sale_type) for r in records]
    if len(keys)!=len(set(keys)): raise ValueError("Duplicate grade/sale type; explicit disambiguation required")
    return records
