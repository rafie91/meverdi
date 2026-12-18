import json
from pathlib import Path
from urllib.request import Request,urlopen
from django.core.management.base import BaseCommand,CommandError
from market.reference_sources import REFERENCE_URLS,parse_qit,parse_usda_pdf,parse_inc_feed

class Command(BaseCommand):
    help="Inspect verified public reference endpoints. Dry-run only; no rights assumption or publication."
    def add_arguments(self,parser):
        parser.add_argument("source",choices=list(REFERENCE_URLS))
        mode=parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--live",action="store_true")
        mode.add_argument("--file")
    def handle(self,*args,**opt):
        key=opt["source"]
        try:
            if opt["file"]:raw=Path(opt["file"]).read_bytes()
            else:
                with urlopen(Request(REFERENCE_URLS[key],headers={"User-Agent":"MEVERDI source reader/0.1"}),timeout=20) as r:raw=r.read(5_000_001)
            if len(raw)>5_000_000:raise ValueError("Response too large")
            if key=="qit":data=parse_qit(raw.decode("utf-8-sig"))
            elif key=="inc":data=parse_inc_feed(raw)
            else:data=[parse_usda_pdf(raw,key)]
        except Exception as exc:raise CommandError(str(exc)[:300]) from exc
        self.stdout.write(json.dumps({"source":key,"count":len(data),"review_candidates":data},ensure_ascii=False,indent=2))
        self.stdout.write("Dry run: nothing stored or published.")
