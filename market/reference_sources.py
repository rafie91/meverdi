"""Source-specific reference inspection; no publication or implied reuse permission."""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from html.parser import HTMLParser
from io import BytesIO
import re
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

REFERENCE_URLS={
    "qit":"https://www.qitfoods.com/iranian-pistachio-price/",
    "usda-boston":"https://www.ams.usda.gov/mnreports/bh_fv040.pdf",
    "usda-chicago":"https://www.ams.usda.gov/mnreports/hx_fv040.pdf",
    "inc":"https://inc.nutfruit.org/?s=pistachio&feed=rss2",
}

class QITParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows=[]; self.row=None; self.capture=None; self.depth=0; self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); classes=a.get("class","").split()
        if tag=="tr" and "data-row" in classes:
            self.row={"category":a.get("data-category","")}
        if self.capture:
            if tag==self.capture[1]:self.depth+=1
            return
        if self.row is None:return
        for field,kind,cls in (("name","span","qitpp-name-desktop"),("size","td","col-size-cell"),("price","td","col-price-cell")):
            if tag==kind and cls in classes:
                self.capture=(field,kind,[]);self.depth=1;break
    def handle_data(self,data):
        self.text.append(data)
        if self.capture:self.capture[2].append(data)
    def handle_endtag(self,tag):
        if self.capture and tag==self.capture[1]:
            self.depth-=1
            if not self.depth:
                field,_,parts=self.capture
                self.row[field]=" ".join(" ".join(parts).split())
                self.capture=None
        if tag=="tr" and self.row is not None:
            self.rows.append(self.row);self.row=None

def parse_qit(html):
    parser=QITParser();parser.feed(html)
    text=" ".join(" ".join(parser.text).split())
    if not re.search(r"Pricing basis\s+EXW Rafsanjan, Iran",text,re.I) or not re.search(r"Currency\s+USD per kg",text,re.I):
        raise ValueError("Expected explicit EXW Rafsanjan and USD/kg basis absent")
    m=re.search(r"Last updated:\s*([A-Z][a-z]{2} \d{1,2}, \d{4})\s*-\s*(\d{2}:\d{2}) UTC",text)
    if not m:raise ValueError("Explicit price update date absent")
    observed=datetime.strptime(m.group(1)+" "+m.group(2),"%b %d, %Y %H:%M").replace(tzinfo=timezone.utc)
    if observed>datetime.now(timezone.utc):raise ValueError("Future price timestamp")
    if not parser.rows:raise ValueError("Expected price rows absent")
    results=[]
    for row in parser.rows:
        if not all(k in row for k in ("category","name","size","price")):raise ValueError("Incomplete price row")
        if "contact for price" in row["price"].lower():continue
        match=re.fullmatch(r"\$([0-9]+(?:\.[0-9]{1,2})?)\s*/kg",row["price"])
        if not match:raise ValueError("Unexpected quote format: "+row["price"])
        price=Decimal(match.group(1))
        if price<=0:raise ValueError("Nonpositive quote")
        results.append(dict(row,price=str(price),observed_at=observed.isoformat(),basis="EXW Rafsanjan",currency="USD",unit="kg",kind="supplier reference"))
    if not results:raise ValueError("No numeric price observations")
    return results

def parse_usda_pdf(raw, market):
    from pypdf import PdfReader
    if not raw.startswith(b"%PDF"):raise ValueError("Expected PDF")
    reader=PdfReader(BytesIO(raw))
    if len(reader.pages)>10:raise ValueError("Unexpected report length")
    text=" ".join(" ".join((p.extract_text() or "") for p in reader.pages).split())
    code={"usda-boston":"BH_FV040","usda-chicago":"HX_FV040"}[market]
    if code not in text or "WHOLESALE MARKET PRICES" not in text:raise ValueError("Expected market report missing")
    dates=re.findall(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}",text[:400])
    if not dates:raise ValueError("Report date missing")
    day=datetime.strptime(dates[0],"%B %d, %Y").date()
    if day>datetime.now(timezone.utc).date():raise ValueError("Future report date")
    match=re.search(r"---PISTACHIOS:\s*(.*?)(?=---[A-Z][A-Z ]+:|$)",text,re.I)
    if not match:raise ValueError("Pistachio section missing")
    # Retain package and grade exactly. Do not assume raw, shelled or FOB.
    section=match.group(1).strip()
    if not re.search(r"\b\d+(?:\.\d+)?[\s-]*lb\b",section,re.I):raise ValueError("Package weight not recognized")
    result={"observed_on":day.isoformat(),"market":market,"report_code":code,"quoted_section":section[:600],"basis":"US terminal-market wholesale","status":"manual package/grade review required"}
    # Normalize only these unambiguous single-package cases, retaining the original quote.
    clean=re.sub(r"^(MARKET STEADY|OFFERINGS LIGHT|OFFERINGS VERY LIGHT)\\.\\s*","",section,flags=re.I)
    multi=re.fullmatch(r"cartons\\s+(\\d+)\\s+(\\d+(?:\\.\\d+)?)-lb packages\\s+CALIFORNIA\\s+(\\d+(?:\\.\\d{2})?)(?:-(\\d+(?:\\.\\d{2})?))?",clean,re.I)
    single=re.fullmatch(r"(\\d+(?:\\.\\d+)?)\\s+lb\\s+(sacks|cartons)\\s+CALIFORNIA\\s+(\\d+(?:\\.\\d{2})?)(?:-(\\d+(?:\\.\\d{2})?))?(?:\\s+(Roasted and Salted))?",clean,re.I)
    if multi or single:
        pounds=Decimal(multi.group(1))*Decimal(multi.group(2)) if multi else Decimal(single.group(1))
        match=multi or single
        lo,hi=Decimal(match.group(3)),Decimal(match.group(4) or match.group(3))
        kg=pounds*Decimal("0.45359237")
        if kg<=0 or lo<=0 or hi<lo:raise ValueError("Invalid package quote")
        result.update(package_weight_lb=str(pounds),package_price_low_usd=str(lo),package_price_high_usd=str(hi),
                      low_usd_per_kg=str((lo/kg).quantize(Decimal("0.0001"))),
                      high_usd_per_kg=str((hi/kg).quantize(Decimal("0.0001"))),
                      processing=(single.group(5) if single else None) or "Not specified")
    return result

def parse_inc_feed(raw):
    if len(raw)>2_000_000:raise ValueError("Feed too large")
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():raise ValueError("Unexpected XML declaration")
    root=ET.fromstring(raw)
    if root.tag!="rss":raise ValueError("Expected RSS document")
    result=[];seen=set()
    for item in root.findall("./channel/item"):
        title=(item.findtext("title") or "").strip()
        link=(item.findtext("link") or "").strip()
        dt=(item.findtext("pubDate") or "").strip()
        if not title or not link or not dt:continue
        if "pistachio" not in title.casefold():continue
        url=urlsplit(link)
        if url.scheme!="https" or url.hostname!="inc.nutfruit.org" or url.username or url.path.startswith("/members/"):continue
        if not any(k in title.casefold() for k in ("crop","price","trade","market","export","import","shipment","production","harvest","outlook","supply","demand","regulation")):continue
        try: published=parsedate_to_datetime(dt)
        except (ValueError,TypeError,OverflowError): continue
        if not published.tzinfo or published>datetime.now(timezone.utc):continue
        if link in seen:continue
        seen.add(link);result.append(dict(title=title[:220],url=link,published_at=published.isoformat()))
    return result
