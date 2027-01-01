"""MEVERDI international edition. Dates on briefs describe the underlying release or reporting period."""
NEWS = []
ARTICLES = []
def brief(slug, date, market, topic, photo, title, deck, copy, sources, date_kind='Source date'):
    NEWS.append(dict(slug=slug,date=date,region=market,topic=topic,photo=photo,title=title,
        deck=deck,copy=copy,refs=sources.split(),kind='news',date_kind=date_kind))
def article(slug,market,topic,photo,title,deck,copy,sources):
    ARTICLES.append(dict(slug=slug,date='2026-12-19',region=market,topic=topic,photo=photo,
        title=title,deck=deck,copy=copy,refs=sources.split(),kind='articles',date_kind='Edition'))

brief('nizip-boz-prices-24-december-2026', '2026-12-24', 'Türkiye', 'Exchange', 'kernels', 'Nizip Boz Kavlak falls to TRY 650.50/kg as first-grade kernels hold near TRY 2,000', 'The 24 December bulletin snapshot showed a 2.45% decline in the same Boz Kavlak sale category from the previous day, while first-grade Boz kernels were nearly unchanged.', "The Nizip Commodity Exchange's daily bulletin, as updated at 14:04 local time on 24 December 2026, recorded Boz Kavlak under the HMS sale code at a weighted average of TRY 650.50/kg across eight transactions totalling 12,770.40 kg. The 23 December bulletin snapshot at 15:01 showed TRY 666.85/kg for the same grade and code.\n\nFirst-grade Boz kernels under HMS averaged TRY 2,000.00/kg in two transactions covering 419 kg, compared with TRY 2,000.01/kg in the previous day's snapshot. The ordinary Boz kernel line averaged TRY 1,836.08/kg over three transactions totalling 1,075.30 kg on 24 December.\n\nThe published figures are registered local transactions, not national averages or export offers. These snapshots may be revised; their volumes do not necessarily represent complete trading days. Buyers should compare the same product grade and sale code when assessing a supplier's quotation.", 'nizdec2324', 'Trading date')

brief('nizip-week-51-in-shell','2026-12-18','Türkiye','Exchange','shell',
    "Nizip records 608 tonnes of in-shell Antep pistachio trades in a week",
    "Boz Kavlak made up 56% of the registered weight in the exchange’s Antep in-shell category for 14–18 December.",
    """The Nizip Commodity Exchange logged 160 transactions covering 608.27 tonnes in its Antep in-shell pistachio category in the week ending 18 December 2026. That category includes a separate roasted line and excludes the separately listed Siirt pistachios.

Boz Kavlak accounted for 340.42 tonnes across 85 transactions. The exchange reported averages of TRY 727.66 per kg for HMS and TRY 712.33 per kg for HTS. These are separate registration codes, not two dates or two quotes for delivery.

For buyers, the weekly figures give a local benchmark for this product. Compare offers on the same grade, preparation and delivery terms; the bulletin is not an export quotation or a Türkiye-wide average.""",'nizw51','Period end')

brief('nizip-kernels','2026-12-18','Türkiye','Exchange','kernels',
    'Nizip records 16 kernel trades in a single session',
    'A little over 10.29 tonnes of pistachio kernels changed hands across the categories listed by the exchange.',
    """The Nizip Commodity Exchange recorded 10,299.42 kg of kernels on 18 December. Two first-grade Boz lines accounted for 8,103.02 kg of that volume. Both belong to the same named grade, but the exchange separates their sale types.

The HMS line averaged 1,965.16 Turkish lira per kilogram over six transactions. The HTS line averaged 1,974.11 lira over three. For Meverdi kernels, the corresponding averages were 1,339.04 and 1,386.61 lira.

Those differences describe trades within one session. Reading the two columns as a move from yesterday to today would give a misleading picture. The price table keeps the original codes and the size of each group together.""",'niz','Trading date')

brief('california-buyers','2026-12-16','United States','Outlook','shell',
    'California buyers pause after October’s price rise',
    'AgWest Farm Credit says stocks bought earlier in the year left some resellers with little reason to replenish in November.',
    """The lender’s December update describes a quieter month for pistachio buying after October’s price gains. It reports that some intermediaries had enough lower-cost inventory to cover orders at the time.

Shipment figures give the slowdown a scale. Handlers reported November exports of 74.53 million pounds, down from 155.50 million a year earlier. These figures measure what left handlers, while the lender’s interviews describe purchasing decisions.

One question for the next reporting period is whether buyers place fresh orders as those inventories run down. The shipment report alone cannot tell how much stock importers still hold.""",'west novlb')

brief('us-exports-november','2026-12-15','United States','Trade','port',
    'US pistachio exports fall 52% in November',
    'Handlers shipped 74.5 million pounds overseas. Kernel volumes held up much better than open in-shell shipments.',
    """November exports fell from 155.50 million pounds a year ago to 74.53 million, according to the Administrative Committee for Pistachios. Open in-shell shipments accounted for most of the decline, falling from 148.89 million to 69.80 million pounds.

Kernels followed a different path. Their export weight fell less than 1%, from 2.215 million to 2.200 million pounds. A buyer looking for kernels would see a much more stable month than the headline suggests.

Across September to November, exports reached 242.70 million pounds against 308.48 million a year earlier. That puts the crop-year decline at about 21%, far smaller than the drop in November alone.""",'novlb nov')

brief('spain-orchards','2026-12-14','Spain','Orchards','grove',
    'Spain’s pistachio orchards pass 100,000 hectares',
    'The country added 10,900 hectares in a year. In southern Spain, growers in Jaén are starting to see new plantings reach the processing line.',
    """Spain’s agriculture ministry puts the national pistachio area above 100,000 hectares in its provisional 2026 land survey. The increase of 10,900 hectares covers the whole country. It does not tell buyers how many trees already bear fruit.

The distinction matters in Andalusia. In September, regional broadcaster Canal Sur reported that Appistaco’s processing operation in Jaén expected nearly 260 tonnes that season, about 50 tonnes more than the previous year. Newly productive orchards were one reason for the increase.

At national level, the ministry’s November estimate put the 2026/27 harvest at 39,838 tonnes. That figure is a forecast. The next useful comparison will be with final harvested weight and the proportion of nuts that reach commercial grades.""",'spdec ess spr')

brief('sicily-origin','2026-12-11','Italy','Origin','etna',
    'Sicily’s Raffadali pistachios move to digital tracing',
    'The regional agriculture publication reports that QR passports for Raffadali PDO pistachios are due to become mandatory in January 2027.',
    """Raffadali has introduced a digital passport using a QR code, according to Terrà, the Sicilian regional agriculture publication. Its December report describes a January start for compulsory use within that designation.

The report distinguishes Raffadali’s annual harvest from the traditional alternate-year harvest around Bronte. Both have protected names, but their harvest schedules and production zones differ.

For buyers of paste and chopped nuts, the address of the processing plant answers only one question. To establish where the nuts grew, check the stated origin and the lot’s supporting documents as well.""",'itd cbi21')

brief('greece-thessaly','2026-12-04','Greece','Contracts','shell',
    'Thessaly growers report €11.30/kg for split shells',
    'A Greek cooperative described separate terms for open and closed pistachios as Italian buyers looked for supply.',
    """A representative of the Thessaly pistachio cooperative told AgroTypos that its deal priced open nuts at €11.30 per kilogram and closed nuts at €10.60. The difference for those two specifications was €0.70 per kilogram.

The representative also reported interest from Italian traders. The figures concern an agreement described in the interview. They should not be used as a national exchange average.

Conditions vary within Greece. During the August harvest, the Aegina cooperative had reported a smaller crop after a stronger year. Those island conditions and the Thessaly contract describe different parts of the market.""",'greeceDec gre')

brief('iran-kernel-share','2026-11-21','Iran','Shipments','kernels',
    'Kernels account for 34% of Iran’s early exports',
    'The Iran Pistachio Association put shipments at 28,000 tonnes on an in-shell equivalent basis through the second marketing month.',
    """Kernels and green kernels together accounted for 34% of exports in the association’s early-season report. It put the second marketing month alone at roughly 15,000 tonnes on an in-shell equivalent basis.

The association started the season with 70,000 tonnes carried over and an estimated 120,000 tonnes of production. Its stock account lists 24,000 tonnes of physical export shipments plus a 4,000-tonne adjustment for processing losses.

That distinction explains why the export total in the commentary is higher than the shipment line in the inventory table. Comparing the two without the adjustment would overstate the difference.""",'irn','Period end')

brief('spanish-crop-outlook','2026-11-05','Spain','Forecast','sorting',
    'Madrid forecasts a 39,838-tonne pistachio crop',
    'Spain’s preliminary 2026/27 outlook points to a 17.1% rise from the ministry’s provisional estimate for the previous season.',
    """The Spanish agriculture ministry’s first outlook compares 39,838 tonnes for 2026/27 with 34,017 tonnes for 2025/26. Both figures can change as the ministry updates the series.

Castilla-La Mancha and Andalusia appear separately in the regional breakdown. Reports from individual processing sites, including those in Jaén, are useful signs of local activity. They cannot be added to the national estimate without counting some production twice.""",'spr ess')

brief('turkiye-crop','2026-10-05','Türkiye','Forecast','fruit',
    'Ankara foresees a modest rebound in Türkiye’s crop',
    'The USDA office in Ankara projected a 130,000-tonne harvest for 2026/27 after a smaller crop last season.',
    """The agricultural office’s outlook points to growth of nearly 10%. Market contacts cited the effects of a heavy harvest two seasons earlier, as well as frost and localized hail.

The report covers the national crop. In Nizip, buyers also need to distinguish Boz, Kırmızı and Meverdi lines. Volumes and prices reported for those grades can move quite differently, even within one national crop year.""",'ust niz')

brief('san-juan-orchards','2026-10-03','Argentina','Orchards','kernels',
    'San Juan approaches 10,000 hectares of pistachios',
    'An estimate from provincial officials points to a rapid increase in planting in western Argentina.',
    """Diario de Cuyo cited a provincial estimate of roughly 10,000 hectares of pistachios in San Juan, up from about 6,000 a year earlier. A substantial share of the increase involves young trees.

Argentina’s agricultural research institute, INTA, has separately mapped a promising belt linking southern San Juan with parts of Mendoza, San Luis and La Pampa. The study used local weather and flowering records to identify suitable conditions.

Planting, bearing area and export availability are three different measures. For an example of trade that has already crossed a border, Italy reported receiving 30,004 kg from Argentina in 2025.""",'arg ino aTrade')

brief('andalusia-jaen','2026-09-10','Spain','Andalusia','sorting',
    'New orchards lift intake expectations at a Jaén processor',
    'Appistaco expected nearly 260 tonnes to pass through its El Condado operation during the harvest.',
    """Canal Sur reported a projected increase of about 50 tonnes at the Jaén operation as young orchards started producing. The broadcaster also cited a local payment of €7.40 per kilogram.

The processor’s projection covers a single operation, not all of Andalusia. Its local payment also lacks the detailed grade and delivery terms needed to compare it directly with a Spanish exchange quotation.""",'ess')

brief('gafsa-outlook','2026-07-03','Tunisia','Forecast','fruit',
    'Gafsa expects a 4,900-tonne harvest',
    'The Tunisian governorate’s early outlook was 600 tonnes above the 2025 figure.',
    """Gafsa’s regional agriculture office estimated 4,900 tonnes for 2026, compared with 4,300 tonnes the previous year. The office counted roughly 2.87 million trees across 20,102 hectares, according to reporting carried by WMC.

This estimate covers one governorate. Using the forecast as Tunisia’s total harvest would omit production elsewhere in the country. Import records reported by France and Belgium capture only individual trade routes.""",'tun2 tuntrade')

brief('uzbekistan-nurabad','2026-05-05','Uzbekistan','Orchards','grove',
    'Uzbekistan sets out a ten-year orchard plan for Nurabad',
    'The government’s planting programme targets 50,000 hectares by 2036.',
    """The programme identifies 5,000 hectares of intensive planting for 2026 within a longer plan for the district. Those areas describe planned development. The announcement does not establish how many trees have survived or started bearing.

Trade records offer a separate baseline. Uzbekistan reported about 303 tonnes of pistachio exports in 2025, up from 195 tonnes in 2024. Those earlier shipments cannot be attributed to newly announced orchards.""",'uzb exfull ex24')

# These guides share the editorial template, with distinct explanatory diagrams.
from .buyer_guides import BUYER_GUIDE_TEXT, BUYER_GUIDE_SOURCES
for _guide, (_art, _sources) in BUYER_GUIDE_SOURCES.items():
    _copy = BUYER_GUIDE_TEXT['en'][_guide]
    article(_guide,'Global','Market guides',_art,_copy['title'],_copy['deck'],_copy['copy'],_sources)

from .editorial_series import SERIES_DATES, SERIES_PICTURES, SERIES_REF_KEYS, SERIES_TEXT, SERIES_TOPICS
for _slug, _entry in SERIES_TEXT['en'].items():
    article(_slug, 'Global', SERIES_TOPICS[_slug], SERIES_PICTURES[_slug],
            _entry['title'], _entry['deck'], _entry['copy'], ' '.join(SERIES_REF_KEYS[_slug]))
    ARTICLES[-1]['date'] = SERIES_DATES[_slug]

from .iran_news import IRAN_NEWS
for _slug, _day, _topic, _refs in [('iran-export-offers-december','2026-12-25','Market','irandecmarket iramonth2'),('mahvelat-psyllid-prototype','2026-12-20','Orchards','irandecpsyllid')]:
    _item=IRAN_NEWS['en'][_slug]
    brief(_slug,_day,'Iran',_topic,'',_item['title'],_item['deck'],_item['copy'],_refs)

from .daily_news_20261225 import DAILY_META, DAILY_TEXT
for _slug, _day, _market, _topic, _refs in DAILY_META:
    _item=DAILY_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,'',_item['title'],_item['deck'],_item['copy'],_refs)

# Source-verified reference photographs for the seven 25 December newsroom briefs.
_NEWS_PHOTO_MAP = {
  "iran-export-offers-december": "news-iran-offers",
  "mahvelat-psyllid-prototype": "news-iran-orchard",
  "turkiye-production-2026-final": "news-turkiye-harvest",
  "turkiye-pistachio-export-rebound-2026": "news-turkiye-trade",
  "us-farm-law-export-promotion": "news-usa-farm",
  "bronte-pdo-consultation": "news-italy-bronte",
  "italy-pistachio-import-reliance": "news-italy-imports"
}
for _story in NEWS:
    if _story['slug'] in _NEWS_PHOTO_MAP:
        _story['photo'] = _NEWS_PHOTO_MAP[_story['slug']]

from .daily_news_20261226 import DAILY_META as DAY26_META, DAILY_TEXT as DAY26_TEXT
for _slug, _day, _market, _topic, _refs in DAY26_META:
    _item=DAY26_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,'news-iran-kerman-leaching',_item['title'],_item['deck'],_item['copy'],_refs)
    NEWS[-1]['publication_date'] = '2026-12-26'

from .turkey_weekly import WEEKLY_TEXT, WEEKLY_REFS, WEEKLY_SLUG
_w=WEEKLY_TEXT["en"][WEEKLY_SLUG]
brief(WEEKLY_SLUG,"2026-12-25","Türkiye","Exchange","weekly-nizip-w52",
      _w["title"],_w["deck"],_w["copy"]," ".join(WEEKLY_REFS),"Period end")

from .daily_news_20261227 import DAILY_META as DAY27_META, DAILY_TEXT as DAY27_TEXT
for _slug, _day, _market, _topic, _photo, _refs in DAY27_META:
    _item=DAY27_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs)
    NEWS[-1]['publication_date'] = '2026-12-27'

from .daily_news_20261228 import DAILY_META as DAY28_META, DAILY_TEXT as DAY28_TEXT
for _slug, _day, _market, _topic, _photo, _refs, _date_kind in DAY28_META:
    _item=DAY28_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs,_date_kind)
    NEWS[-1]['publication_date'] = '2026-12-28'

from .daily_news_20261229 import DAILY_META as DAY29_META, DAILY_TEXT as DAY29_TEXT
for _slug, _day, _market, _topic, _photo, _refs, _date_kind in DAY29_META:
    _item=DAY29_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs,_date_kind)
    NEWS[-1]['publication_date'] = '2026-12-29'

from .daily_news_20261230 import DAILY_META as DAY30_META, DAILY_TEXT as DAY30_TEXT
for _slug, _day, _market, _topic, _photo, _refs, _date_kind in DAY30_META:
    _item=DAY30_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs,_date_kind)
    NEWS[-1]['publication_date'] = '2026-12-30'

from .daily_news_20261231 import DAILY_META as DAY31_META, DAILY_TEXT as DAY31_TEXT
for _slug, _day, _market, _topic, _photo, _refs, _date_kind in DAY31_META:
    _item=DAY31_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs,_date_kind)
    NEWS[-1]['publication_date'] = '2026-12-31'

from .daily_news_20270101 import DAILY_META as JAN1_META, DAILY_TEXT as JAN1_TEXT
for _slug, _day, _market, _topic, _photo, _refs, _date_kind in JAN1_META:
    _item=JAN1_TEXT['en'][_slug]
    brief(_slug,_day,_market,_topic,_photo,_item['title'],_item['deck'],_item['copy'],_refs,_date_kind)
    NEWS[-1]['publication_date'] = '2027-01-01'
