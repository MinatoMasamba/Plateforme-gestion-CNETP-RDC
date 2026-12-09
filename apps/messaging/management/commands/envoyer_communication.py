"""Opérations techniques sur une communication, via les mêmes services que la console."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import PermissionDenied, ValidationError

from apps.core.models import User
from apps.messaging.communication_models import CommunicationCampaign, CommunicationRecipient
from apps.messaging.communication_services import (
    deliver_communication_emails,
    recipient_counts,
    retry_failed,
    send_campaign,
    send_test,
)


class Command(BaseCommand):
    help = "Inspecte, teste, envoie ou relance une communication officielle par sa référence UUID."

    def add_arguments(self, parser):
        parser.add_argument('reference')
        parser.add_argument('--user', help='Identifiant de l’acteur habilité (par défaut : premier superutilisateur).')
        parser.add_argument('--test', metavar='EMAIL', help='Envoi de test vers une adresse interne autorisée.')
        parser.add_argument('--send', action='store_true', help='Déclenche l’envoi collectif après confirmation explicite.')
        parser.add_argument('--retry', action='store_true', help='Relance uniquement les destinataires en échec.')
        parser.add_argument('--confirm', help='Jeton de confirmation : ENVOYER-<référence>.')
        parser.add_argument('--deliver', action='store_true', help='Traite immédiatement la file d’envoi (utile sans broker).')

    def handle(self, *args, **options):
        campaign = CommunicationCampaign.objects.filter(reference=options['reference']).first()
        if not campaign:
            raise CommandError('Communication introuvable pour cette référence.')
        actor = self._actor(options.get('user'))
        try:
            if options.get('test'):
                address = send_test(campaign, actor, options['test'])
                self.stdout.write(self.style.SUCCESS(f'Test envoyé à {address}.'))
            elif options.get('retry'):
                count = retry_failed(campaign, actor)
                self.stdout.write(self.style.SUCCESS(f'Relance programmée pour {count} destinataire(s).'))
            elif options.get('send'):
                expected = f'ENVOYER-{campaign.reference}'
                if options.get('confirm') != expected:
                    raise CommandError(f'Confirmation exigée : --confirm {expected}')
                send_campaign(campaign, actor, confirm=True)
                self.stdout.write(self.style.SUCCESS('Envoi collectif lancé.'))
            else:
                counts = recipient_counts(campaign)
                self.stdout.write(f'{campaign.title} — {campaign.get_status_display()}')
                self.stdout.write(f'Destinataires : {counts.get("TOTAL", 0)}')
                for status in (CommunicationRecipient.Status.SENT, CommunicationRecipient.Status.PENDING,
                               CommunicationRecipient.Status.FAILED, CommunicationRecipient.Status.SKIPPED):
                    self.stdout.write(f'  {status}: {counts.get(status, 0)}')
                return
            if options.get('deliver') or getattr(settings, 'CELERY_TASK_ALWAYS_EAGER', False):
                result = deliver_communication_emails(campaign.pk)
                self.stdout.write(self.style.SUCCESS(f'Résultat fournisseur : {result}'))
        except (ValidationError, PermissionDenied) as exc:
            raise CommandError('; '.join(getattr(exc, 'messages', [str(exc)])))

    def _actor(self, username):
        actor = User.objects.filter(username=username, is_active=True).first() if username else None
        actor = actor or User.objects.filter(is_superuser=True, is_active=True).order_by('pk').first()
        if not actor:
            raise CommandError('Aucun acteur habilité disponible ; précisez --user.')
        return actor
