import csv
from decimal import Decimal, InvalidOperation
from datetime import date
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.core.exceptions import ValidationError
from market.models import Series, Observation

class Command(BaseCommand):
    help = "Validate and import normalized, source-attributed CSV observations as drafts only."
    def add_arguments(self, parser):
        parser.add_argument("file")
    def handle(self,*args,**options):
        try:
            with open(options["file"], encoding="utf-8-sig", newline="") as stream, transaction.atomic():
                reader=csv.DictReader(stream)
                required={"series_slug","observed_on","source_url","source_reference","low","high"}
                if not required.issubset(reader.fieldnames or []):
                    raise CommandError("CSV missing columns: "+str(required-set(reader.fieldnames or [])))
                created=skipped=0
                for n,row in enumerate(reader,2):
                    try:
                        s=Series.objects.get(slug=row["series_slug"])
                        key=dict(series=s,observed_on=date.fromisoformat(row["observed_on"]),source_reference=row["source_reference"])
                        if not key["source_reference"].strip():
                            raise ValueError("Source reference required")
                        if Observation.objects.filter(**key).exists():
                            skipped+=1
                            continue
                        value=lambda name: Decimal(row[name]) if row.get(name) else None
                        obj=Observation(**key,source_url=row["source_url"],low=value("low"),high=value("high"),
                            average=value("average"),volume_kg=value("volume_kg"),crop_year=row.get("crop_year",""),notes=row.get("notes",""),status="draft")
                        obj.save()
                        created+=1
                    except (Series.DoesNotExist,ValidationError,ValueError,InvalidOperation) as exc:
                        raise CommandError(f"CSV line {n}: {exc}") from exc
        except OSError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS(f"{created} drafts imported, {skipped} existing skipped. No public prices changed."))
