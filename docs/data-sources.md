# Price collection and source assessment (2026-12-18)

The 13 candidates below were located through public source research. This is a source inventory, not a claim that all feeds are technically accessible or licensed for republication.

| Source | URL | Coverage |
|---|---|---|
| Gaziantep Commodity Exchange | https://www.gtb.org.tr/gunluk-bulten | Registered transactions: Türkiye; daily bulletin; min/max/mean, quantity and sales type |
| Nizip Commodity Exchange | https://www.niziptb.org.tr/tr/en/fiyat-bulteni | Registered transactions: Türkiye; daily registered trades; product grades and volumes |
| USDA AMS Specialty Crops Market News | https://mymarketnews.ams.usda.gov/general-resources/Specialty-Crops | Wholesale assessments: US terminal market reports; package-specific prices; API registration required |
| Iran Pistachio Association | https://iranpistachio.org/en/statistical-archive/current-crop-year | Crop and shipments: Iran; monthly shipments, stock and crop estimates |
| Iran Pistachio Association historical archive | https://www.iranpistachio.org/fa/services/archive | Historical data: Historical production and exports; historical Hamburg price archive |
| BourseEye | https://bourseeye.com/commodities/1505/پسته | Warehouse certificate data: Iran; derivative of exchange certificate prices; verify official contract and currency |
| QIT Foods | https://www.qitfoods.com/iranian-pistachio-price/ | Supplier reference: Iran; commercial reference quotes, not independently verified trades |
| Darys | https://darysco.com/en/fandoghi-round-pistachio/ | Supplier reference: Iran; offer validity and product specifications; not transaction data |
| USDA FAS PSD | https://fas.usda.gov/data/production/commodity/0577907 | Crop and trade statistics: International production, supply, distribution; marketing-year estimates |
| Administrative Committee for Pistachios | https://acpistachios.org/industry-resources/statistics-archives/ | Crop and shipments: US crop, shipment and inventory reports |
| UN Comtrade | https://comtrade.un.org/en/api-docs | Trade statistics: HS 080251 in-shell, 080252 shelled; trade value and net weight |
| Expana | https://www.expanamarkets.com/markets/nuts-dried-fruit-food-ingredients/nut-prices/pistachio-prices/ | Licensed price assessments: International coverage; commercial license required |
| Mundus Agri | https://www.mundus-agri.eu/ | News and licensed assessments: Market reports; subscription and reuse review required |

## Priority

1. Gaziantep and Nizip exchange bulletins. Keep exact Turkish grade, sales type, transaction date, TRY/kg and volume; parse localized number formatting explicitly. A bulletin inspected via search results lists registered price ranges and averages. Direct pages fetched successfully on 2026-12-18. Strict date/format/turnover-checked adapters are implemented in market/exchanges.py and collect_exchange.py. Historical Gaziantep (2026-10-28) returned 10 reconciled rows; Nizip (2026-12-17) returned 1 and passed live collection. Gaziantep's requested 2026-12-17 bulletin returned the previous day's heading and no table; the adapter rejected it.
2. USDA AMS public market reports. Obtain a MyMarketNews API key through the official portal (https://mymarketnews.ams.usda.gov/mymarketnews-api), identify report IDs and package net weight, then normalize without conflating roasted salted wholesale packages and raw export lots.
3. Iran: confirm the primary Iran Mercantile Exchange contract feed and contract specifications; BourseEye is a secondary source. Warehouse certificates differ from physical market prices; IRR and toman must remain distinct. Establish a separate, consent-based panel of Rafsanjan suppliers for dated EXW/FOB offers with grade, size, packaging and quote validity.
4. UN Comtrade: calculate statistical unit value only when reported trade value and positive net weight are present. Separate 080251 and 080252, reporter, partner, flow, period. Respect terms and API limits; label as trade unit value, not spot market price.
5. Iran Pistachio Association, USDA FAS and ACP: crop, exports and inventory context. Licensed sources (Expana, Mundus Agri) require clearance before copying data or content; use links and original analysis where permitted.

## Ingestion and editorial process

- Run `python manage.py seed_sources` to initialize pending source records. Confirm data access, licensing and attribution with each publisher; record the decision and date in rights notes.
- Create a Series through Django admin with exact product, origin, market, unit, currency, basis and source. A series must represent a comparable specification.
- Import normalized CSV using `python manage.py import_prices observations.csv`. Required columns: series_slug, observed_on (ISO date), source_url, source_reference, low, high. Optional: average, volume_kg, crop_year, notes. All imports are drafts, validated and atomic; duplicate keys are skipped. No invented values.
- Review original source record and comparable specification, approve reuse, then publish manually. Only approved published observations are visible or downloadable. Correct via reviewed admin edits; implement immutable revision history before launch.
- Proposed collection cadence: exchange bulletins daily after close; USDA AMS on report publication; supplier quotes weekly; shipment and trade statistics monthly. Two exchange adapters are implemented and tested in dry-run mode; USDA, Iran and trade feeds plus scheduling remain separate integration milestones. Do not schedule or publish until source-specific reuse and access have been reviewed.

## Launch acceptance

No global composite index until comparable series and published methodology exist. No fabricated news, prices or market forecasts. Add publisher identity, affiliation disclosure, correction contact and privacy notice before enabling indexing. Confirm trademark/naming rights.
