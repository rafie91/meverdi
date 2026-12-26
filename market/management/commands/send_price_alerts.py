from django.core.management.base import BaseCommand, CommandError
from market.price_alerts import dispatch

class Command(BaseCommand):
    help = "Check explicit opt-ins against comparable published price series. Dry-run unless --send."

    def add_arguments(self, parser):
        parser.add_argument("--send", action="store_true", help="Send verified price alerts via the configured dedicated mail service")
        parser.add_argument("--limit", type=int, default=100, help="Maximum number of newly changed subscriptions to consider")

    def handle(self, *args, **options):
        limit=options["limit"]
        if not 1<=limit<=500:
            raise CommandError("--limit must be 1–500")
        try:
            result=dispatch(send=options["send"],limit=limit)
        except RuntimeError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(("SEND" if options["send"] else "DRY RUN")+" · "+", ".join(f"{k}={v}" for k,v in result.items()))
