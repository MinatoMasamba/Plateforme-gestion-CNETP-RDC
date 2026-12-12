from django.core.management.base import BaseCommand
from django.utils import timezone
import time
from apps.governance.models import CTM
from apps.governance.temporary_sc import close_and_archive


class Command(BaseCommand):
    help = 'Ferme les SC temporaires échues et conserve leurs travaux dans une archive privée.'

    def add_arguments(self, parser):
        parser.add_argument('--watch', action='store_true', help='Surveiller les échéances sans Celery Beat.')
        parser.add_argument('--interval', type=int, default=30)

    def handle(self, **options):
        while True:
            self.close_due()
            if not options['watch']:
                break
            time.sleep(max(5, min(60, options['interval'])))

    def close_due(self):
        scopes = CTM.objects.exclude(scope_mode='PERMANENT').filter(closes_at__lte=timezone.now(), closure_archive__isnull=True)
        count = 0
        for sc in scopes:
            try:
                archive = close_and_archive(sc)
                if archive:
                    count += 1
            except Exception as error:
                self.stderr.write(f'SC {sc.pk} : archivage à reprendre ({type(error).__name__}). Les accès restent bloqués par l’échéance.')
        self.stdout.write(f'{count} SC temporaire(s) fermée(s) et archivée(s).')
