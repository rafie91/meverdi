"""Bounded historical import; reuse review and explicit dates are mandatory."""
from datetime import date, timedelta
from pathlib import Path
from time import sleep
import json
from django.core.management import BaseCommand, CommandError, call_command
from django.utils import timezone
from market.models import Source

class Command(BaseCommand):
    help = "Review/import a bounded interval of daily exchange bulletins. All stored rows remain drafts."
    def add_arguments(self, parser):
        parser.add_argument("source", choices=["gaziantep","nizip"])
        parser.add_argument("start")
        parser.add_argument("end")
        mode=parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--directory", help="Authorized local HTML files named YYYY-MM-DD.html")
        mode.add_argument("--live", action="store_true")
        parser.add_argument("--store", action="store_true")
        parser.add_argument("--delay", type=int, default=5)
    def handle(self,*args,**opt):
        try:
            start,end=date.fromisoformat(opt["start"]),date.fromisoformat(opt["end"])
        except ValueError as exc:
            raise CommandError("Dates must be YYYY-MM-DD") from exc
        days=(end-start).days+1
        if not 1<=days<=366 or end>timezone.localdate():
            raise CommandError("Specify a past or current interval of 1–366 days")
        if opt["live"] and (days>31 or opt["delay"]<5):
            raise CommandError("Live historical checks are limited to 31 calendar days and at least five seconds between requests; use approved bulk exports for longer intervals.")
        try: source=Source.objects.get(slug=opt["source"])
        except Source.DoesNotExist as exc:raise CommandError("Run seed_sources first") from exc
        if (opt["live"] or opt["store"]) and source.rights!="approved":
            raise CommandError("Review and approve source access/reuse before bulk collection or storage")
        if opt["directory"] and not Path(opt["directory"]).is_dir():
            raise CommandError("Local archive directory does not exist")
        report={"source":source.slug,"start":str(start),"end":str(end),"store":opt["store"],"processed":[],"missing":[],"rejected":[]}
        for offset in range(days):
            day=start+timedelta(days=offset)
            kwargs={"store":opt["store"]}
            if opt["directory"]:
                path=Path(opt["directory"])/(day.isoformat()+".html")
                if not path.is_file():
                    report["missing"].append(str(day));continue
                kwargs["html"]=str(path)
            else:
                if offset:sleep(opt["delay"])
                kwargs["live"]=True
            try:
                call_command("collect_exchange",source.slug,str(day),stdout=self.stdout,stderr=self.stderr,**kwargs)
                report["processed"].append(str(day))
            except CommandError as exc:
                report["rejected"].append({"date":str(day),"reason":str(exc)[:300]})
                # Stop live requests on network, permission or format failures; never bypass restrictions.
                if opt["live"]:break
        self.stdout.write(json.dumps(report,ensure_ascii=False,indent=2))
        if report["rejected"]:
            raise CommandError("Some bulletins were rejected; inspect the report before continuing.")
