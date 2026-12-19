"""Editorial calendar: dates and sources only as announced by the organizers."""
from datetime import date
from html import escape
import json
from pathlib import Path

_DATA = json.loads(Path(__file__).with_name('events_2027.json').read_text(encoding='utf-8'))
COPY = _DATA['copy']
EVENTS = tuple(sorted(_DATA['events'], key=lambda row: (row['start'], row['name'])))
REGIONS = {'eu': 'Europe', 'asia': 'Asia', 'na': 'North America', 'me': 'Middle East & Türkiye'}
CATEGORIES = {'food': 'Food trade', 'sweets': 'Sweets & bakery', 'organic': 'Organic & natural',
              'ingredients': 'Ingredients & processing', 'private': 'Private label'}
TITLE = '2027 food trade shows'
INTRO = 'A calendar for pistachio and ingredient buyers. Dates are as announced; check the official site before making travel plans.'

def calendar_markup(title, line_filter):
    heading = title('Exhibitions', TITLE, INTRO)
    filters = line_filter('Search exhibitions or cities',
                          [('', 'All regions'), *REGIONS.items()],
                          [('', 'All categories'), *CATEGORIES.items()])
    filters = filters.replace('aria-label="Filter by category"', 'aria-label="All regions"')
    filters = filters.replace('aria-label="Filter by topic"', 'aria-label="All categories"')
    cards = []
    for index, row in enumerate(EVENTS, 1):
        start, end = (date.fromisoformat(row[k]).isoformat() for k in ('start', 'end'))
        name, place, source = (escape(row[k]) for k in ('name', 'place', 'source'))
        region, category = (escape(row[k]) for k in ('region', 'category'))
        label = f'<time datetime="{start}">{start}</time>'
        if end != start:
            label += f' – <time datetime="{end}">{end}</time>'
        cards.append(f'<article class="harvest-card" data-item data-event data-key="{region}" data-topic-key="{category}" data-words="{place}">'
                     f'<p class="details"><bdi>{label}</bdi></p><h2 id="event-{index}"><bdi>{name}</bdi></h2>'
                     f'<p class="details"><span>{place}</span> · <span>{escape(CATEGORIES[category])}</span></p>'
                     f'<p class="details"><a class="textlink" aria-describedby="event-{index}" href="{source}">Official event site</a></p></article>')
    return (heading + '<section data-filterable class="event-index">' + filters
            + '<div class="marketgrid">' + ''.join(cards) + '</div>'
            + '<p data-empty hidden>No exhibitions match these filters.</p></section>')
