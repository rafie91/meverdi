"""Collect only link metadata into a private editorial queue."""
from datetime import datetime
from pathlib import Path
from urllib.request import Request,urlopen
from django.core.management.base import BaseCommand,CommandError
from django.db import transaction
from market.models import NewsCandidate
from market.reference_sources import REFERENCE_URLS,parse_inc_feed

class Command(BaseCommand):
    help="Inspect INC market headlines and optionally queue link metadata for human review; no articles are published."
    def add_arguments(self,parser):
        mode=parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--live",action="store_true")
        mode.add_argument("--file")
        parser.add_argument("--store",action="store_true")
    def handle(self,*args,**opt):
        try:
            if opt["file"]:raw=Path(opt["file"]).read_bytes()
            else:
                with urlopen(Request(REFERENCE_URLS["inc"],headers={"User-Agent":"MEVERDI editorial link reader/0.1"}),timeout=20) as r:
                    raw=r.read(2_000_001)
            records=parse_inc_feed(raw)
        except Exception as exc:raise CommandError(str(exc)[:300]) from exc
        created=0
        if opt["store"]:
            with transaction.atomic():
                for record in records:
                    _,new=NewsCandidate.objects.get_or_create(url=record["url"],defaults={
                        "title":record["title"],"source_name":"International Nut and Dried Fruit Council (INC)",
                        "source_published_at":datetime.fromisoformat(record["published_at"])})
                    created+=int(new)
        self.stdout.write(f"{len(records)} candidate links; {created} newly queued. No article published.")
        for record in records:self.stdout.write(record["published_at"]+" | "+record["title"]+" | "+record["url"])
