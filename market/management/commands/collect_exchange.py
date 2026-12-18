import hashlib, json
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify
from django.utils import timezone
from market.models import Source, Series, Observation
from market.exchanges import bulletin_url, parse_bulletin

class Command(BaseCommand):
    help="Inspect a dated public bulletin; default is dry run. Store drafts only after source rights are approved."
    def add_arguments(self,parser):
        parser.add_argument("source",choices=["gaziantep","nizip"])
        parser.add_argument("date",help="Bulletin day, YYYY-MM-DD")
        mode=parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--html",help="Locally acquired bulletin HTML")
        mode.add_argument("--live",action="store_true",help="One public request; do not bypass restrictions")
        parser.add_argument("--store",action="store_true",help="Save normalized observations as drafts")
    def handle(self,*args,**opt):
        key=opt["source"]
        try: day=date.fromisoformat(opt["date"])
        except ValueError as exc: raise CommandError("Invalid date") from exc
        if day>timezone.localdate(): raise CommandError("Future bulletin date")
        try: source=Source.objects.get(slug=key)
        except Source.DoesNotExist as exc: raise CommandError("Run seed_sources first") from exc
        if opt["store"] and source.rights!="approved":
            raise CommandError("Source reuse rights must be reviewed and approved before storage")
        url=bulletin_url(key,day)
        try:
            if opt["html"]: raw=Path(opt["html"]).read_bytes()
            else:
                req=Request(url,headers={"User-Agent":"MEVERDI source reader/0.1"})
                with urlopen(req,timeout=20) as response:
                    raw=response.read(5_000_001)
            if len(raw)>5_000_000: raise ValueError("Bulletin exceeds size limit")
            rows=parse_bulletin(key,day,raw.decode("utf-8-sig"))
        except (OSError,ValueError,UnicodeError) as exc: raise CommandError(str(exc)) from exc
        self.stdout.write(f"{key} {day}: {len(rows)} reconciled pistachio rows")
        if not opt["store"]:
            for r in rows:
                self.stdout.write(f"{r.product} | {r.sale_type} | TRY/kg {r.low}–{r.high}; mean {r.average}; {r.volume} kg")
            self.stdout.write("Dry run: no observations stored or published.")
            return
        created=skipped=0
        with transaction.atomic():
            for r in rows:
                # The exchange location does not establish farm origin.
                # Preserve grade and sale type as distinct series rather than combining them.
                identity=hashlib.sha256((key+"|"+r.product+"|"+r.sale_type).encode()).hexdigest()[:12]
                slug=(slugify(key+"-"+r.product)[:35]+"-"+identity)
                s,_=Series.objects.get_or_create(slug=slug,defaults=dict(
                    title=f"{source.name}: {r.product} ({r.sale_type})"[:180],
                    origin="Not specified",product_form="Exchange classification",grade=r.product[:100],
                    market=source.name,basis=r.sale_type[:100],currency="TRY",unit="kg",kind="transaction",
                    source=source,description="Registered transactions; original grade and sale type retained. Farm origin is not independently established."))
                if s.source_id!=source.pk or s.currency!="TRY" or s.unit!="kg" or s.kind!="transaction" or s.grade!=r.product[:100] or s.basis!=r.sale_type[:100]:
                    raise CommandError("Existing series definition differs; review before importing")
                ref=f"{day}|{r.product}|{r.sale_type}"[:220]
                existing=Observation.objects.filter(series=s,observed_on=day,source_reference=ref).first()
                if existing:
                    if (existing.low,existing.high,existing.average,existing.volume_kg)!=(r.low,r.high,r.average,r.volume):
                        raise CommandError("Revised bulletin differs; review correction manually")
                    skipped+=1
                    continue
                Observation.objects.create(series=s,observed_on=day,source_url=url,source_reference=ref,
                    low=r.low,high=r.high,average=r.average,volume_kg=r.volume,status="draft",
                    notes=json.dumps({"original_cells":r.original,"transaction_amount_try":str(r.amount),"trades":r.count},ensure_ascii=False))
                created+=1
        self.stdout.write(self.style.SUCCESS(f"{created} drafts stored; {skipped} unchanged. No public prices changed."))
