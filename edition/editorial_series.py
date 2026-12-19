"""Published multilingual editorial series, with immutable source references."""
from pathlib import Path
import json
from urllib.parse import urlsplit

DATA = json.loads(Path(__file__).with_name('editorial_series.json').read_text(encoding='utf-8'))
LANGUAGES = ('en', 'fa', 'tr', 'ar', 'ru', 'zh', 'it', 'de')
SERIES_DATE = DATA['date']
STORIES = DATA['stories']
SERIES_TEXT = {lang: {} for lang in LANGUAGES}
SERIES_REFS = {}
SERIES_SLUGS = tuple(row['slug'] for row in STORIES)
SERIES_TOPICS = {}
SERIES_DATES = {}
SERIES_REF_KEYS = {}
SERIES_PICTURES = {}

for row in STORIES:
    slug = row['slug']
    SERIES_TOPICS[slug] = row['topic']
    SERIES_DATES[slug] = row.get('date', SERIES_DATE)
    SERIES_PICTURES[slug] = 'editorial-' + row['theme']
    keys = []
    for i, source in enumerate(row['sources'], 1):
        url = source['url']
        assert urlsplit(url).scheme == 'https' and urlsplit(url).hostname
        key = f'series-{slug}-{i}'
        SERIES_REFS[key] = (source['label'], 'Article reference', SERIES_DATES[slug], url)
        keys.append(key)
    SERIES_REF_KEYS[slug] = keys
    for lang in LANGUAGES:
        item = row['locales'][lang]
        copy = '\n\n'.join(f'# {heading}\n{paragraph}' for heading, paragraph in item['sections'])
        SERIES_TEXT[lang][slug] = {'title': item['title'], 'deck': item['deck'], 'copy': copy}
