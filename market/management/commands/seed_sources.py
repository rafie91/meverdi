from django.core.management.base import BaseCommand
from market.models import Source

SOURCES = [
  [
    "gaziantep",
    "Gaziantep Commodity Exchange",
    "https://www.gtb.org.tr/gunluk-bulten",
    "Registered transactions",
    "Türkiye; daily bulletin; min/max/mean, quantity and sales type"
  ],
  [
    "nizip",
    "Nizip Commodity Exchange",
    "https://www.niziptb.org.tr/tr/en/fiyat-bulteni",
    "Registered transactions",
    "Türkiye; daily registered trades; product grades and volumes"
  ],
  [
    "usda-ams",
    "USDA AMS Specialty Crops Market News",
    "https://mymarketnews.ams.usda.gov/general-resources/Specialty-Crops",
    "Wholesale assessments",
    "US terminal market reports; package-specific prices; API registration required"
  ],
  [
    "iran-pistachio-association",
    "Iran Pistachio Association",
    "https://iranpistachio.org/en/statistical-archive/current-crop-year",
    "Crop and shipments",
    "Iran; monthly shipments, stock and crop estimates"
  ],
  [
    "ipa-archive",
    "Iran Pistachio Association historical archive",
    "https://www.iranpistachio.org/fa/services/archive",
    "Historical data",
    "Historical production and exports; historical Hamburg price archive"
  ],
  [
    "bourseeye",
    "BourseEye",
    "https://bourseeye.com/commodities/1505/پسته",
    "Warehouse certificate data",
    "Iran; derivative of exchange certificate prices; verify official contract and currency"
  ],
  [
    "qit",
    "QIT Foods",
    "https://www.qitfoods.com/iranian-pistachio-price/",
    "Supplier reference",
    "Iran; commercial reference quotes, not independently verified trades"
  ],
  [
    "darys",
    "Darys",
    "https://darysco.com/en/fandoghi-round-pistachio/",
    "Supplier reference",
    "Iran; offer validity and product specifications; not transaction data"
  ],
  [
    "usda-fas",
    "USDA FAS PSD",
    "https://fas.usda.gov/data/production/commodity/0577907",
    "Crop and trade statistics",
    "International production, supply, distribution; marketing-year estimates"
  ],
  [
    "acp",
    "Administrative Committee for Pistachios",
    "https://acpistachios.org/industry-resources/statistics-archives/",
    "Crop and shipments",
    "US crop, shipment and inventory reports"
  ],
  [
    "comtrade",
    "UN Comtrade",
    "https://comtrade.un.org/en/api-docs",
    "Trade statistics",
    "HS 080251 in-shell, 080252 shelled; trade value and net weight"
  ],
  [
    "expana",
    "Expana",
    "https://www.expanamarkets.com/markets/nuts-dried-fruit-food-ingredients/nut-prices/pistachio-prices/",
    "Licensed price assessments",
    "International coverage; commercial license required"
  ],
  [
    "mundus",
    "Mundus Agri",
    "https://www.mundus-agri.eu/",
    "News and licensed assessments",
    "Market reports; subscription and reuse review required"
  ]
]

class Command(BaseCommand):
    help = "Register researched source candidates without granting publication rights."
    def handle(self,*args,**options):
        for slug,name,url,category,coverage in SOURCES:
            Source.objects.get_or_create(slug=slug, defaults=dict(name=name,url=url,category=category,
                coverage=coverage,rights="pending",rights_note="Verify access and reuse terms before ingestion or public publication."))
        self.stdout.write(self.style.SUCCESS(f"{len(SOURCES)} source candidates registered; rights unchanged."))
