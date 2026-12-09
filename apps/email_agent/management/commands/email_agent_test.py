"""Injecte des e-mails fictifs pour tester l'agent sans boîte IMAP réelle."""
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.test import override_settings

from apps.email_agent.services.pipeline import process_raw_message

SCENARIOS = {
    'connu': (
        "Ma sous-commission",
        "Bonjour, pouvez-vous me confirmer ma sous-commission et mon groupe de travail ?",
    ),
    'mot_de_passe': (
        "Mot de passe oublié",
        "Bonjour, j'ai oublié mon mot de passe et je ne parviens pas à me connecter.",
    ),
    'camera': (
        "Problème de caméra",
        "Ma caméra ne fonctionne pas lors des conférences, que faire ?",
    ),
    'jetons': (
        "Contestation de mes jetons de présence",
        "Je conteste le montant de mes jetons de présence pour la dernière session.",
    ),
}


def _build_raw(sender, subject, body, message_id=None):
    message = EmailMessage()
    message['From'] = sender
    message['To'] = settings.DEFAULT_FROM_EMAIL
    message['Subject'] = subject
    message['Date'] = formatdate(localtime=True)
    message['Message-ID'] = message_id or make_msgid(domain='test.cne-itp.local')
    message.set_content(body)
    return message.as_bytes()


class Command(BaseCommand):
    help = (
        "Injecte un e-mail fictif et exécute le pipeline de l'agent. "
        "Utile pour valider DRAFT sans configurer IMAP."
    )

    def add_arguments(self, parser):
        parser.add_argument('--from', dest='sender', help="Adresse de l'expéditeur.")
        parser.add_argument('--subject', default="Demande de test")
        parser.add_argument('--body', default="Bonjour, ceci est un test de l'agent e-mail.")
        parser.add_argument('--message-id', dest='message_id')
        parser.add_argument(
            '--scenario', choices=sorted(SCENARIOS),
            help="Scénario prédéfini (objet et corps).",
        )
        parser.add_argument(
            '--unknown', action='store_true',
            help="Simuler un expéditeur inconnu (doit être ignoré).",
        )
        parser.add_argument(
            '--send', action='store_true',
            help="Utiliser le mode AUTO (envoi réel possible). Par défaut, force DRAFT.",
        )

    def handle(self, *args, **options):
        from apps.experts.models import Expert

        subject = options['subject']
        body = options['body']
        if options['scenario']:
            subject, body = SCENARIOS[options['scenario']]

        sender = options['sender']
        if options['unknown']:
            sender = sender or 'inconnu@example.test'
        elif not sender:
            expert = (
                Expert.objects.filter(status='ACTIVE')
                .exclude(user__email='')
                .select_related('user')
                .first()
            )
            if expert is None:
                raise CommandError(
                    "Aucun expert actif avec e-mail. Fournir --from ou lancer seed_e2e."
                )
            sender = expert.user.email

        raw = _build_raw(sender, subject, body, message_id=options['message_id'])
        mode = 'AUTO' if options['send'] else 'DRAFT'
        with override_settings(EMAIL_AGENT_MODE=mode):
            inbound = process_raw_message(raw)

        self.stdout.write(self.style.SUCCESS(
            f"E-mail {inbound.message_id} — statut : {inbound.get_status_display()}"
            + (f" ({inbound.ignore_reason})" if inbound.ignore_reason else '')
        ))
        reply = inbound.replies.order_by('-created_at').first()
        if reply:
            self.stdout.write(
                f"Réponse : {reply.get_status_display()} | catégorie={reply.category} "
                f"| confiance={reply.confidence} | escalade={reply.escalated}"
            )
            self.stdout.write('---')
            self.stdout.write(reply.body)
