from datetime import datetime, timezone
from unittest.mock import patch
from django.test import TestCase


@patch('django.utils.timezone.now', return_value=datetime(2026, 12, 19, 18, 30, tzinfo=timezone.utc))
class HomeCalendarTests(TestCase):
    def test_current_month_and_no_invented_events(self, _now):
        for prefix in ('', '/fa', '/ar', '/tr', '/ru', '/zh', '/it', '/de'):
            with self.subTest(prefix=prefix):
                response=self.client.get(prefix+'/')
                self.assertContains(response, 'data-month="2026-12"')
                self.assertContains(response, 'aria-current="date"', count=1)
                self.assertContains(response, 'href="?month=2027-01#home-calendar"')
                self.assertNotContains(response, 'class="has-event"')
                self.assertNotContains(response, '<!--home-calendar-->')
        self.assertContains(self.client.get('/fa/'), 'برای این ماه نمایشگاهی در فهرست نیست.')

    def test_every_event_day_and_cross_month_overlap(self, _now):
        jan=self.client.get('/fa/?month=2027-01')
        self.assertContains(jan, 'data-month="2027-01"')
        for day in range(23, 28):
            self.assertContains(jan, f'datetime="2027-01-{day}"', count=2 if day in (23,26,27) else 1)
        html=jan.content.decode()
        marked=html.split('class="has-event"')
        self.assertTrue(any('datetime="2027-01-25"' in block and 'SIGEP World' in block.split('</a>')[0] for block in marked[1:]))
        self.assertContains(jan, 'href="/fa/events/#event-')
        feb=self.client.get('/de/?month=2027-02')
        self.assertContains(feb, 'Februar 2027')
        self.assertContains(feb, 'ISM Cologne')
        self.assertContains(feb, 'datetime="2027-02-03"')
        self.assertContains(feb, 'Vollständiger Kalender')

    def test_invalid_or_unavailable_month_does_not_break_homepage(self, _now):
        for value in ('2027-13','9999-12','2027-1','<script>'):
            response=self.client.get('/fa/', {'month':value})
            self.assertContains(response,'data-month="2026-12"')
            self.assertNotContains(response,'<script>#home-calendar')
