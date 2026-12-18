"""Notifications aux membres du groupe de travail lors de la vie d'une norme."""

import logging

from django.conf import settings
from django.db import transaction
from django.urls import reverse

from apps.experts.models import Expert
from apps.mobileapp.signals import create_notification_for_user

logger = logging.getLogger(__name__)


def notify_norm_intake(norme, decision=None):
    """Notifier le secrétaire à la soumission, puis le créateur après décision."""
    review_url = f"{settings.SITE_URL.rstrip('/')}{reverse('web:norm_intake_detail', args=[norme.pk])}"
    profile_url = f"{settings.SITE_URL.rstrip('/')}{reverse('web:expert_activity_library')}"
    if decision is None:
        secretary = norme.wg.secretary if norme.wg_id else None
        if not secretary or not secretary.user_id:
            logger.warning('Norme %s en attente sans secrétaire WG désigné.', norme.pk)
            return
        recipient = secretary.user
        title = f"Norme à examiner — {norme.reference_number}"
        body = (f"{norme.created_by.get_full_name() or norme.created_by.username} a soumis « {norme.title} » "
                f"à votre groupe de travail. Ouvrez le contenu et choisissez Accepter ou Refuser : {review_url}")
        url = review_url
    else:
        recipient = norme.created_by
        if not recipient:
            return
        title = f"Norme {norme.get_intake_status_display().lower()} — {norme.reference_number}"
        body = (f"La norme « {norme.title} » a été {norme.get_intake_status_display().lower()} "
                f"par le secrétaire du groupe de travail. Consultez votre bibliothèque : {profile_url}")
        if norme.intake_rejection_reason:
            body += f"\nMotif : {norme.intake_rejection_reason}"
        url = profile_url
    data = {'norme_id': norme.pk, 'action_url': url, 'intake_status': norme.intake_status}
    transaction.on_commit(lambda: create_notification_for_user(
        recipient, title=title, body=body, notification_type='NORM_SUBMISSION',
        priority='HIGH' if decision is None else 'NORMAL', data=data,
    ))


def _norm_working_group(norme, actor=None):
    """Retourner le WG de la norme, avec repli sur le WG principal du créateur."""
    if norme.wg_id:
        return norme.wg

    if actor is None:
        return None

    expert = Expert.objects.filter(user=actor).first()
    if expert is None:
        return None

    affectation = (
        expert.governance_affectations
        .select_related('wg')
        .filter(wg__isnull=False)
        .order_by('-is_primary_wg', 'pk')
        .first()
    )
    return affectation.wg if affectation else None


def build_norm_editor_url(norme, version_number=None):
    """Construire le lien profond vers l'éditeur de normes de l'espace de travail."""
    site_url = settings.SITE_URL.rstrip('/')
    editor_url = f"{site_url}{reverse('web:app')}?norme_id={norme.pk}&mode=edit"
    if version_number:
        editor_url += f"&version={version_number}"
    return editor_url


def _norm_recipients(working_group, actor=None):
    """Membres actifs du WG disposant d'une adresse email."""
    recipients = (
        Expert.objects
        .filter(governance_affectations__wg=working_group, user__is_active=True)
        .exclude(user__email='')
        .exclude(user__email__isnull=True)
        .select_related('user')
        .distinct()
    )
    if actor is not None and actor.pk is not None:
        recipients = recipients.exclude(user_id=actor.pk)
    return recipients


def notify_working_group_norm_event(norme, event, version=None, actor=None):
    """Créer une notification (web + email) pour les membres du WG de la norme.

    ``event`` vaut ``created`` pour une nouvelle norme ou ``version`` pour une
    nouvelle version. L'échec d'envoi ne doit jamais bloquer l'enregistrement de
    la norme ; les erreurs sont journalisées.
    """
    try:
        working_group = _norm_working_group(norme, actor=actor)
        if working_group is None:
            logger.info('Aucun WG associé à la norme %s : notification ignorée.', norme.pk)
            return

        version_number = getattr(version, 'version_number', None)
        editor_url = build_norm_editor_url(norme, version_number=version_number)

        if event == 'created':
            title = f"Nouvelle norme dans votre GT — {norme.reference_number}"
            body = (
                f"La norme « {norme.title} » vient d'être créée dans le groupe de "
                f"travail {working_group}."
            )
            event_label = "Nouvelle norme"
            action_label = "Ouvrir la norme dans l'éditeur"
        else:
            title = f"Nouvelle version v{version_number} — {norme.reference_number}"
            body = (
                f"La norme « {norme.title} » a reçu la version v{version_number} "
                f"dans le groupe de travail {working_group}."
            )
            event_label = f"Nouvelle version v{version_number}"
            action_label = "Ouvrir la version dans l'éditeur"

        data = {
            'norme_id': norme.pk,
            'norm_title': norme.title,
            'norm_reference': norme.reference_number,
            'version_number': version_number,
            'wg_id': working_group.pk,
            'wg_name': str(working_group),
            'event_label': event_label,
            'action_label': action_label,
            'action_url': editor_url,
        }

        for expert in _norm_recipients(working_group, actor=actor):
            create_notification_for_user(
                expert.user,
                title=title,
                body=body,
                notification_type='NORM_UPDATE',
                priority='NORMAL',
                data=data,
            )
    except Exception:
        logger.exception(
            'Erreur lors de la notification du WG pour la norme %s (%s)',
            getattr(norme, 'pk', None),
            event,
        )
