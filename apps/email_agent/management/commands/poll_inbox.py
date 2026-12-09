from django.core.management.base import BaseCommand

from apps.email_agent.services.inbox import poll_inbox


class Command(BaseCommand):
    help = "Relève la boîte IMAP et traite les e-mails des experts (agent CNE-ITP)."

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=50, help='Nombre maximum de messages.')

    def handle(self, *args, **options):
        result = poll_inbox(limit=options['limit'])
        self.stdout.write(self.style.SUCCESS(str(result)))
