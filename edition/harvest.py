"""National 2024 harvest comparison; never substitute shipments or total plantings.

FAOSTAT QCL bulk release retrieved 2026-12-19, item 223, elements 5312 and 5510.
Spain: MAPA table reported by USDA (2024); Italy: 41,193 quintals per ISTAT via CREA.
Greece: INC estimate on an in-shell basis for the 2024 harvest (marketing year 2024/25).
A = official figure; E = estimated; I = imputed; INC = industry estimate.
"""

YEAR = 2024
HARVEST_SOURCE = "https://www.fao.org/faostat/en/#data/QCL"
HARVEST_INTRO = "Compare countries by harvested area and in-shell pistachio production for the same year."
HARVEST_NOTE = "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero."
SUPPLEMENTARY_SOURCES = {
  "Spain · MAPA via USDA": "https://apps.fas.usda.gov/newgainapi/api/Report/DownloadReportByFileName?fileName=Tree+Nuts+Annual_Madrid_European+Union_E42025-0004#page=9",
  "Italy · ISTAT via CREA": "https://valoreincampo.crea.gov.it/wp-content/uploads/2026/02/Con-la-qualita-certificata-il-conto-torna_Terra-e-vita-2026.pdf#page=2",
  "Greece · INC": "https://inc.nutfruit.org/wp-content/uploads/2026/03/Nutfruit_March2026_LowRes_links_.pdf#page=77"
}
EXTRA_REGIONS = {"China": "Asia"}
HARVEST = {
  "Afghanistan": {
    "area": [
      2139,
      "I"
    ],
    "production": [
      2825.38,
      "I"
    ]
  },
  "Australia": {
    "area": [
      4406,
      "I"
    ],
    "production": [
      4450,
      "A"
    ]
  },
  "China": {
    "area": [
      26801,
      "E"
    ],
    "production": [
      78986.11,
      "E"
    ]
  },
  "Iran": {
    "area": [
      269080,
      "I"
    ],
    "production": [
      316141.98,
      "I"
    ]
  },
  "Syria": {
    "area": [
      60526,
      "A"
    ],
    "production": [
      83796,
      "A"
    ]
  },
  "Tunisia": {
    "area": [
      26958,
      "E"
    ],
    "production": [
      3135.33,
      "E"
    ]
  },
  "Türkiye": {
    "area": [
      484529,
      "A"
    ],
    "production": [
      383000,
      "A"
    ]
  },
  "United States": {
    "area": [
      197893,
      "A"
    ],
    "production": [
      498950,
      "A"
    ]
  },
  "Uzbekistan": {
    "area": [
      2680,
      "A"
    ],
    "production": [
      338.31,
      "A"
    ]
  },
  "Spain": {
    "area": [
      34437,
      "A"
    ],
    "production": [
      24201,
      "A"
    ]
  },
  "Italy": {
    "production": [
      4119.3,
      "A"
    ]
  },
  "Greece": {
    "production": [
      6000,
      "INC"
    ]
  }
}
HARVEST_COPY = {
  "fa": {
    "Growing regions": "مناطق تولید پسته",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "کشورها را از نظر سطح برداشت و تولید پسته با پوست سخت در یک سال مقایسه کنید.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "سطح برداشت شامل زمین‌هایی نیست که آن سال از آن‌ها محصول برداشت نشده، از جمله باغ‌های جوانِ هنوز بی‌بار. نبود آمار به معنی صفر نیست.",
    "Find a region or country": "جست‌وجوی منطقه یا کشور",
    "All continents": "همهٔ قاره‌ها",
    "Sort countries": "مرتب‌سازی کشورها",
    "Sort by production": "بر اساس تولید",
    "Sort by harvested area": "بر اساس سطح برداشت",
    "Area harvested": "سطح برداشت",
    "In-shell production": "تولید با پوست سخت",
    "Not reported": "گزارش نشده",
    "FAO estimate": "برآورد فائو",
    "No matching country. Try another region or continent.": "کشوری پیدا نشد. منطقه یا قارهٔ دیگری را امتحان کنید.",
    "FAOSTAT · Crops and livestock products": "فائواستات · محصولات کشاورزی و دامی",
    "ha": "هکتار",
    "t": "تن",
    "Africa": "آفریقا",
    "Americas": "آمریکا",
    "Asia": "آسیا",
    "Europe": "اروپا",
    "Oceania": "اقیانوسیه",
    "Afghanistan": "افغانستان",
    "Argentina": "آرژانتین",
    "Australia": "استرالیا",
    "China": "چین",
    "Greece": "یونان",
    "Iran": "ایران",
    "Italy": "ایتالیا",
    "Spain": "اسپانیا",
    "Syria": "سوریه",
    "Tunisia": "تونس",
    "Türkiye": "ترکیه",
    "United States": "ایالات متحده",
    "Uzbekistan": "ازبکستان",
    "Spain · MAPA via USDA": "اسپانیا · وزارت کشاورزی از طریق USDA",
    "Italy · ISTAT via CREA": "ایتالیا · مؤسسه آمار از طریق CREA",
    "Greece · INC": "یونان · شورای بین‌المللی خشکبار",
    "INC estimate": "برآورد شورای بین‌المللی خشکبار"
  },
  "tr": {
    "Growing regions": "Antep fıstığı üretim bölgeleri",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "Ülkeleri aynı yılın hasat alanı ve kabuklu Antep fıstığı üretimine göre karşılaştırın.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "Hasat alanı, henüz ürün vermeyen genç bahçeler de dahil olmak üzere o yıl hasat edilmeyen arazileri kapsamaz. Eksik veri sıfır demek değildir.",
    "Find a region or country": "Bölge veya ülke bul",
    "All continents": "Tüm kıtalar",
    "Sort countries": "Ülkeleri sırala",
    "Sort by production": "Üretime göre sırala",
    "Sort by harvested area": "Hasat alanına göre sırala",
    "Area harvested": "Hasat alanı",
    "In-shell production": "Kabuklu üretim",
    "Not reported": "Bildirilmedi",
    "FAO estimate": "FAO tahmini",
    "No matching country. Try another region or continent.": "Eşleşen ülke yok. Başka bir bölge veya kıta deneyin.",
    "FAOSTAT · Crops and livestock products": "FAOSTAT · Bitkisel ve hayvansal ürünler",
    "ha": "ha",
    "t": "t",
    "Africa": "Afrika",
    "Americas": "Amerika",
    "Asia": "Asya",
    "Europe": "Avrupa",
    "Oceania": "Okyanusya",
    "Afghanistan": "Afganistan",
    "Argentina": "Arjantin",
    "Australia": "Avustralya",
    "China": "Çin",
    "Greece": "Yunanistan",
    "Iran": "İran",
    "Italy": "İtalya",
    "Spain": "İspanya",
    "Syria": "Suriye",
    "Tunisia": "Tunus",
    "Türkiye": "Türkiye",
    "United States": "Amerika Birleşik Devletleri",
    "Uzbekistan": "Özbekistan",
    "Spain · MAPA via USDA": "İspanya · USDA üzerinden MAPA",
    "Italy · ISTAT via CREA": "İtalya · CREA üzerinden ISTAT",
    "Greece · INC": "Yunanistan · INC",
    "INC estimate": "INC tahmini"
  },
  "ar": {
    "Growing regions": "مناطق إنتاج الفستق",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "قارن بين البلدان حسب المساحة المحصودة وإنتاج الفستق بقشره في السنة نفسها.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "لا تشمل المساحة المحصودة الأراضي التي لم تُحصد في تلك السنة، ومنها البساتين الفتية التي لم تبدأ بالإثمار. غياب البيانات لا يعني صفراً.",
    "Find a region or country": "ابحث عن منطقة أو بلد",
    "All continents": "جميع القارات",
    "Sort countries": "ترتيب البلدان",
    "Sort by production": "حسب الإنتاج",
    "Sort by harvested area": "حسب المساحة المحصودة",
    "Area harvested": "المساحة المحصودة",
    "In-shell production": "الإنتاج بالقشر",
    "Not reported": "لم يُبلّغ عنه",
    "FAO estimate": "تقدير الفاو",
    "No matching country. Try another region or continent.": "لا يوجد بلد مطابق. جرّب منطقة أو قارة أخرى.",
    "FAOSTAT · Crops and livestock products": "فاوستات · المحاصيل والمنتجات الحيوانية",
    "ha": "هكتار",
    "t": "طن",
    "Africa": "أفريقيا",
    "Americas": "الأمريكتان",
    "Asia": "آسيا",
    "Europe": "أوروبا",
    "Oceania": "أوقيانوسيا",
    "Afghanistan": "أفغانستان",
    "Argentina": "الأرجنتين",
    "Australia": "أستراليا",
    "China": "الصين",
    "Greece": "اليونان",
    "Iran": "إيران",
    "Italy": "إيطاليا",
    "Spain": "إسبانيا",
    "Syria": "سوريا",
    "Tunisia": "تونس",
    "Türkiye": "تركيا",
    "United States": "الولايات المتحدة",
    "Uzbekistan": "أوزبكستان",
    "Spain · MAPA via USDA": "إسبانيا · وزارة الزراعة عبر USDA",
    "Italy · ISTAT via CREA": "إيطاليا · ISTAT عبر CREA",
    "Greece · INC": "اليونان · INC",
    "INC estimate": "تقدير INC"
  },
  "ru": {
    "Growing regions": "Регионы производства фисташек",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "Сравните страны по убранной площади и производству фисташек в скорлупе за один год.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "Убранная площадь не включает земли, с которых в этом году не собирали урожай, в том числе молодые неплодоносящие сады. Отсутствие данных не означает ноль.",
    "Find a region or country": "Найти регион или страну",
    "All continents": "Все континенты",
    "Sort countries": "Сортировка стран",
    "Sort by production": "По объёму производства",
    "Sort by harvested area": "По убранной площади",
    "Area harvested": "Убранная площадь",
    "In-shell production": "Производство в скорлупе",
    "Not reported": "Нет данных",
    "FAO estimate": "Оценка ФАО",
    "No matching country. Try another region or continent.": "Страны не найдены. Попробуйте выбрать другой регион или континент.",
    "FAOSTAT · Crops and livestock products": "FAOSTAT · Продукция растениеводства и животноводства",
    "ha": "га",
    "t": "т",
    "Africa": "Африка",
    "Americas": "Америка",
    "Asia": "Азия",
    "Europe": "Европа",
    "Oceania": "Океания",
    "Afghanistan": "Афганистан",
    "Argentina": "Аргентина",
    "Australia": "Австралия",
    "China": "Китай",
    "Greece": "Греция",
    "Iran": "Иран",
    "Italy": "Италия",
    "Spain": "Испания",
    "Syria": "Сирия",
    "Tunisia": "Тунис",
    "Türkiye": "Турция",
    "United States": "США",
    "Uzbekistan": "Узбекистан",
    "Spain · MAPA via USDA": "Испания · MAPA через USDA",
    "Italy · ISTAT via CREA": "Италия · ISTAT через CREA",
    "Greece · INC": "Греция · INC",
    "INC estimate": "Оценка INC"
  },
  "zh": {
    "Growing regions": "开心果产区",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "按同一年度的收获面积和带壳开心果产量比较各国。",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "收获面积不包括当年未采收的土地，例如尚未结果的幼龄果园。缺少数据不等于零。",
    "Find a region or country": "查找地区或国家",
    "All continents": "所有大洲",
    "Sort countries": "国家排序",
    "Sort by production": "按产量排序",
    "Sort by harvested area": "按收获面积排序",
    "Area harvested": "收获面积",
    "In-shell production": "带壳产量",
    "Not reported": "未报告",
    "FAO estimate": "粮农组织估计",
    "No matching country. Try another region or continent.": "未找到符合条件的国家，请尝试其他地区或大洲。",
    "FAOSTAT · Crops and livestock products": "FAOSTAT · 农作物与畜牧产品",
    "ha": "公顷",
    "t": "吨",
    "Africa": "非洲",
    "Americas": "美洲",
    "Asia": "亚洲",
    "Europe": "欧洲",
    "Oceania": "大洋洲",
    "Afghanistan": "阿富汗",
    "Argentina": "阿根廷",
    "Australia": "澳大利亚",
    "China": "中国",
    "Greece": "希腊",
    "Iran": "伊朗",
    "Italy": "意大利",
    "Spain": "西班牙",
    "Syria": "叙利亚",
    "Tunisia": "突尼斯",
    "Türkiye": "土耳其",
    "United States": "美国",
    "Uzbekistan": "乌兹别克斯坦",
    "Spain · MAPA via USDA": "西班牙 · MAPA（经 USDA）",
    "Italy · ISTAT via CREA": "意大利 · ISTAT（经 CREA）",
    "Greece · INC": "希腊 · INC",
    "INC estimate": "INC 估计"
  },
  "it": {
    "Growing regions": "Aree di produzione del pistacchio",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "Confronta i paesi per superficie raccolta e produzione di pistacchi in guscio nello stesso anno.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "La superficie raccolta esclude i terreni non raccolti in quell’anno, compresi i giovani impianti non ancora produttivi. Un dato mancante non equivale a zero.",
    "Find a region or country": "Cerca un’area o un paese",
    "All continents": "Tutti i continenti",
    "Sort countries": "Ordina i paesi",
    "Sort by production": "Ordina per produzione",
    "Sort by harvested area": "Ordina per superficie raccolta",
    "Area harvested": "Superficie raccolta",
    "In-shell production": "Produzione in guscio",
    "Not reported": "Non disponibile",
    "FAO estimate": "Stima FAO",
    "No matching country. Try another region or continent.": "Nessun paese corrispondente. Prova un’altra area o un altro continente.",
    "FAOSTAT · Crops and livestock products": "FAOSTAT · Colture e prodotti zootecnici",
    "ha": "ha",
    "t": "t",
    "Africa": "Africa",
    "Americas": "Americhe",
    "Asia": "Asia",
    "Europe": "Europa",
    "Oceania": "Oceania",
    "Afghanistan": "Afghanistan",
    "Argentina": "Argentina",
    "Australia": "Australia",
    "China": "Cina",
    "Greece": "Grecia",
    "Iran": "Iran",
    "Italy": "Italia",
    "Spain": "Spagna",
    "Syria": "Siria",
    "Tunisia": "Tunisia",
    "Türkiye": "Turchia",
    "United States": "Stati Uniti",
    "Uzbekistan": "Uzbekistan",
    "Spain · MAPA via USDA": "Spagna · MAPA via USDA",
    "Italy · ISTAT via CREA": "Italia · ISTAT via CREA",
    "Greece · INC": "Grecia · INC",
    "INC estimate": "Stima INC"
  },
  "de": {
    "Growing regions": "Pistazien-Anbauregionen",
    "Compare countries by harvested area and in-shell pistachio production for the same year.": "Vergleichen Sie Länder anhand der Erntefläche und der Produktion von Pistazien in Schale im selben Jahr.",
    "Harvested area excludes land not harvested that year, including young orchards not yet producing. Missing data are not zero.": "Die Erntefläche umfasst keine Flächen, die im betreffenden Jahr nicht abgeerntet wurden, auch keine jungen Anlagen ohne Ertrag. Fehlende Angaben sind keine Nullwerte.",
    "Find a region or country": "Region oder Land suchen",
    "All continents": "Alle Kontinente",
    "Sort countries": "Länder sortieren",
    "Sort by production": "Nach Produktion sortieren",
    "Sort by harvested area": "Nach Erntefläche sortieren",
    "Area harvested": "Erntefläche",
    "In-shell production": "Produktion in Schale",
    "Not reported": "Nicht gemeldet",
    "FAO estimate": "FAO-Schätzung",
    "No matching country. Try another region or continent.": "Kein passendes Land. Versuchen Sie eine andere Region oder einen anderen Kontinent.",
    "FAOSTAT · Crops and livestock products": "FAOSTAT · Pflanzliche und tierische Erzeugnisse",
    "ha": "ha",
    "t": "t",
    "Africa": "Afrika",
    "Americas": "Amerika",
    "Asia": "Asien",
    "Europe": "Europa",
    "Oceania": "Ozeanien",
    "Afghanistan": "Afghanistan",
    "Argentina": "Argentinien",
    "Australia": "Australien",
    "China": "China",
    "Greece": "Griechenland",
    "Iran": "Iran",
    "Italy": "Italien",
    "Spain": "Spanien",
    "Syria": "Syrien",
    "Tunisia": "Tunesien",
    "Türkiye": "Türkei",
    "United States": "Vereinigte Staaten",
    "Uzbekistan": "Usbekistan",
    "Spain · MAPA via USDA": "Spanien · MAPA über USDA",
    "Italy · ISTAT via CREA": "Italien · ISTAT über CREA",
    "Greece · INC": "Griechenland · INC",
    "INC estimate": "INC-Schätzung"
  }
}
