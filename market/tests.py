from datetime import date
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, SimpleTestCase, override_settings
from django.utils import timezone
from .models import Source, Series, Observation
from .exchanges import gaziantep_row, nizip_row, parse_bulletin

class PriceTests(TestCase):
    def setUp(self):
        self.source=Source.objects.create(slug="test",name="Test fixture",url="https://example.com/data",category="test",coverage="Synthetic test data",rights="pending")
        self.series=Series.objects.create(slug="test",title="Test series",origin="Unspecified",product_form="In shell",market="Test",basis="EXW",currency="USD",unit="kg",kind="offer",source=self.source)
    def obs(self,**kwargs):
        return Observation(series=self.series,observed_on=timezone.localdate(),source_url="https://example.com/data",source_reference="synthetic",low=10,high=12,average=11,**kwargs)
    def test_seed(self):
        call_command("seed_sources")
        self.assertEqual(Source.objects.count(),14)
        call_command("seed_sources")
        self.assertEqual(Source.objects.count(),14)
    def test_pending_source_cannot_publish(self):
        with self.assertRaises(ValidationError): self.obs(status="published").save()
    def test_draft_invisible(self):
        self.obs().save()
        self.assertEqual(self.client.get("/prices/test/").status_code,404)
        self.assertNotContains(self.client.get("/"),"Test series")
    def test_valid_publication_and_revocation(self):
        self.source.rights="approved"; self.source.save()
        self.obs(status="published").save()
        response=self.client.get("/prices/test/")
        self.assertContains(response,"Test series")
        self.assertContains(response,"application/ld+json")
        self.assertContains(self.client.get("/prices/test/data.csv"),"synthetic")
        self.source.rights="restricted"; self.source.save()
        self.assertEqual(self.client.get("/prices/test/").status_code,404)
        self.assertEqual(self.client.get("/prices/test/data.csv").status_code,404)
    def test_invalid_range(self):
        o=self.obs(); o.high=9
        with self.assertRaises(ValidationError): o.save()
    @override_settings(PUBLIC_INDEXING=False)
    def test_staging_not_indexed(self):
        self.assertContains(self.client.get("/"),"noindex,nofollow")
        self.assertContains(self.client.get("/robots.txt"),"Disallow: /")
        self.assertEqual(self.client.get("/sitemap.xml").status_code,404)
    @override_settings(PUBLIC_INDEXING=True)
    def test_sitemap_when_enabled(self):
        self.assertContains(self.client.get("/sitemap.xml"),"/methodology/")
    def test_pages(self):
        for url in ("/","/prices/","/news/","/sources/","/methodology/"):
            self.assertEqual(self.client.get(url).status_code,200,url)

class ParserTests(SimpleTestCase):
    def test_gaziantep_scale(self):
        # Synthetic rows: comma is ambiguous for thousands-sized prices.
        row=["ANTEP FIS.TEST","1,900","2,100","2,000","100","KG","200.000,000","HTS","2","Daily"]
        self.assertEqual(gaziantep_row(row).average,Decimal(2000))
        row=["ANTEP FIS.TEST","700,000","900,000","800,000","100","KG","80.000,000","HTS","2","Daily"]
        self.assertEqual(gaziantep_row(row).average,Decimal(800))
    def test_nizip_mixed_locale(self):
        row=["TEST PISTACHIO","700,00","800,00","750,00","1,200.00 KG","900.000,00","HMS","2"]
        self.assertEqual(nizip_row(row).volume,Decimal(1200))
    def test_reject_inconsistent(self):
        row=["TEST PISTACHIO","700,00","800,00","750,00","1,200.00 KG","5,00","HMS","2"]
        with self.assertRaises(ValueError): nizip_row(row)
    def test_date_gate(self):
        with self.assertRaises(ValueError): parse_bulletin("gaziantep",date(2026,1,1),"<html></html>")
