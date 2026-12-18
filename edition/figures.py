# Values in the WITS extracts are thousands of current USD and kg.
# Subnational observations, crop-year figures and customs records stay separate.
regions=[
 ('Spain','Andalusia & Castilla-La Mancha','Europe','>100,000 ha','Planted area · 2026','spdec','Spain’s latest provisional survey counts both young and bearing trees. A processor in Jaén expected to handle close to 260 tonnes in 2026.','ess','spain-orchards'),
 ('Italy','Sicily · Bronte & Raffadali','Europe','4,149 t','National harvest · 2025','cbi21','CBI cites ISTAT for the national crop and 3,954 hectares of production area. Bronte’s traditional two-year harvest cycle differs from Raffadali’s annual one.','itd','sicily-origin'),
 ('United States','California & the US market','Americas','33,808 t','Export shipments · Nov 2026','nov','November’s export volume includes 998 tonnes of kernels. The committee tracks shipments leaving handlers by product form and destination.','novlb','us-exports-november'),
 ('Greece','Aegina & Thessaly','Europe','€11.30/kg','Thessaly contract · Dec 2026','greeceDec','The reported agreement is for open-shell nuts. Aegina growers separately reported a smaller local crop during the August harvest.','gre','greece-thessaly'),
 ('Iran','Iranian crop & shipments','Asia','28,000 t','Exports · through 21 Nov 2026','irn','The industry association expresses this figure in in-shell equivalents. The first two marketing months include 24,000 tonnes shipped and 4,000 tonnes of processing adjustments.','wIran','iran-kernel-share'),
 ('Türkiye','Gaziantep · Nizip','Asia','10,299 kg','Kernel trades · 18 Dec 2026','niz','Nizip registered 16 trades across all kernel grades. The Ankara report forecasts national production of 130,000 tonnes for 2026/27.','ust','nizip-kernels'),
 ('Argentina','San Juan & Mendoza','Americas','≈10,000 ha','San Juan estimate · Oct 2026','arg','San Juan’s estimate describes plantings in one province. INTA has mapped suitable growing areas extending into parts of Mendoza, San Luis and La Pampa.','ino','san-juan-orchards'),
 ('Australia','Murray River Valley & Wokurna','Oceania','3,000 t','In-shell crop · 2024/25','ausNew','New South Wales and Victoria together accounted for 78.6% of output. The local handbook runs to June, unlike calendar-year trade reports.','ausNew','murray-valley'),
 ('Tunisia','Gafsa','Africa','4,900 t','Gafsa forecast · Jul 2026','tun2','Local officials expected a larger harvest than the previous 4,300 tonnes. This is a regional estimate and excludes other governorates.','tuntrade','gafsa-outlook'),
 ('Syria','National crop balance','Asia','20,000 t','In-shell crop · 2025/26','usdanew','USDA put the crop at half the previous season’s 40,000 tonnes. The import records below describe individual destinations for Syrian nuts.','syrtrade','alternate-bearing'),
 ('Uzbekistan','Nurabad district','Asia','50,000 ha','Planting target · 2026–36','uzb','The government announced a ten-year orchard programme. Planned hectares cannot be counted as existing orchards or marketable production.','exfull','uzbekistan-nurabad'),
 ('Afghanistan','South Asian trade','Asia','1,441 t','Imports by India · 2025','afgtrade','India reported purchasing this volume from Afghanistan. It covers one customs route and says nothing about total national production.','afgtrade','reading-shell-trade'),
]
# Single-session rows from the Nizip bulletin. Price and quantity retain the published precision.
session=[
 ('Boz kavlak','HMS',615.40,850,723.80,91997.82,27),
 ('Boz kavlak','HTS',750,750,750,8333,1),
 ('Roasted in-shell','HMS',850,850,850,12500,3),
 ('Kırmızı kavlak','HMS',625,632,628.67,8230,4),
 ('Kırmızı kavlak','HTS',650,1044.99,675.81,8229.69,2),
 ('Boz kernel · grade 1','HMS',1835,2120,1965.16,3275.42,6),
 ('Boz kernel · grade 1','HTS',1881.24,2000,1974.11,4827.60,3),
 ('Kırmızı kernel','HMS',1290,1290,1290,259.20,1),
 ('Kırmızı kernel · grade 1','HTS',1336.94,1336.94,1336.94,259.20,1),
 ('Meverdi kernel','HMS',1335,1345,1339.04,839,2),
 ('Meverdi kernel','HTS',1386.14,1390.59,1386.61,839,3)]
# ACP shipments in tonnes, November 2025 and November 2026, each monthly period standalone.
shipments=[('Vietnam',20755.50,7766.07),('Hong Kong',8932.05,6212.78),('China',3714.02,4307.50),('Germany',3112.69,2134.65),('India',1521,1383.03),('Spain',1842.23,1086.83),('Italy',1912.97,934.08),('Türkiye',5432.06,669.47),('United Arab Emirates',1942.30,538.24),('Australia',159.67,218.64),('Greece',19.96,39.92),('Portugal',59.88,19.96),('Argentina',39.92,2.85)]
forms=[('Open in-shell',67536.07,31659.23),('Closed shell',1478.16,723.01),('Shelling stock',514.07,427.83),('Kernels',1004.87,998.06),('Total exports',70533.17,33808.13)]
crop=[('United States',498952,716676),('Iran',217000,225000),('Türkiye',385000,120000),('European Union',37100,50000),('Syria',40000,20000),('World',1178052,1131676)]
products=[
 ('In-shell pistachios','shell','HS 080251','Fresh or dried nuts sold with their shells. A meaningful comparison needs the variety, nut count and share of open shells.','31,659 t','US open in-shell export shipments in November 2026. Reported separately from closed shells and shelling stock.','hs1 nov','reading-shell-trade'),
 ('Kernels & green kernels','kernels','HS 080252','Fresh or dried shelled pistachios. The code alone does not identify green colour, peeling, grade or the share of intact kernels.','34%','Share of early Iranian exports attributed to kernels and green kernels through the second marketing month of the 2026 crop.','hs2 irn','iran-kernel-share'),
 ('Roasted pistachios','sorting','Processed nuts','Roasting, salting and flavouring change the product a buyer is comparing. Confirm processing, salt level and pack format.','₺850/kg','Three registered HMS trades in Nizip on 18 December 2026, covering 12,500 kg of roasted pistachios.','niz cbi11','nizip-kernels'),
 ('Pure paste & butter','paste','Industrial ingredients','Gelato makers and confectioners use ground nuts to add flavour and fat. Check the nut percentage, roast, texture and any added oils.','100%','Pistachio content of one Bronte PDO paste in the Caraci catalogue. A single formulation does not define the whole market.','monte eud','paste-and-cream'),
 ('Cream & fillings','gelato','Formulated products','Compare sugar, milk ingredients and fat alongside the pistachio content. A finished cream can be ready for filling or spreading.','35%','Pistachio in one supplier’s formulation, combining 28% non-EU and 7% Sicilian pistachios. This is a recipe example.','crem eud','paste-and-cream'),
 ('Chopped nuts & granules','kernels','Cut ingredients','Chopped kernels add texture to chocolate, ice cream and cakes. Request the particle-size range and the proportion of fines.','100 g / 1 kg','Pack sizes in a Bronte granella listing. These are product specifications, not traded quantities.','gram eud','italy-processing'),
 ('Flour & powder','sorting','Milled nuts','Fine particles disperse through pastry and biscuit mixes. Milling and added ingredients matter when comparing specifications.','1 kg','Vacuum pack in a Bronte flour listing. HS 110630 groups products from across Chapter 8. The total cannot be attributed to pistachio flour.','far hsfl eud','italy-processing')
]
