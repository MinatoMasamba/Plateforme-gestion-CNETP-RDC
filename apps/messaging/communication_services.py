"""Services métier du centre de communication et d'archivage CNE-ITP."""
import csv
import hashlib
import io
import json
import re
from datetime import date
from html import escape

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Count, Q
from django.template.loader import render_to_string
from django.utils import timezone

from apps.core.models import User
from apps.experts.models import Expert
from apps.governance.models import GroupeCible, MandatOrganisation, Organe
from apps.governance.phoenix_runtime import current_organisation_version
from apps.governance.st_operations import writable
from apps.mobileapp.models import Notification

from .communication_models import (
    CommunicationAttachment,
    CommunicationCampaign,
    CommunicationDeliveryAttempt,
    CommunicationEvent,
    CommunicationRecipient,
    CommunicationTemplate,
    CommunicationVersion,
)
from .dispatch_services import file_metadata, target_recipients
from .models import CommuniqueOfficiel

VALID_ORGANE_STATUSES = ('VALIDATED', 'ACTIVE')
ARCHIVE_STATUSES = (
    CommunicationCampaign.Status.QUEUED,
    CommunicationCampaign.Status.SENDING,
    CommunicationCampaign.Status.SENT,
    CommunicationCampaign.Status.PARTIAL,
    CommunicationCampaign.Status.FAILED,
)
ROLE_LABELS = {
    'MINISTER': 'Ministre',
    'CTC': 'Cellule technique de coordination',
    'COPIL': 'Comité de pilotage',
    'ST': 'Coordination du Secrétariat technique',
    'CONSOLE': 'Administrateurs de la console',
}


def can_manage(user):
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True
    return user.has_perm('messaging.add_communicationcampaign') or user.has_perm('messaging.change_communicationcampaign')


def can_approve(user):
    return bool(user and user.is_authenticated and user.is_active and (user.is_superuser or user.has_perm('messaging.approve_communicationcampaign')))


def can_send(user):
    return bool(user and user.is_authenticated and user.is_active and (user.is_superuser or user.has_perm('messaging.send_communicationcampaign')))


def can_archive(user):
    return bool(user and user.is_authenticated and user.is_active and (user.is_superuser or user.has_perm('messaging.archive_communicationcampaign') or can_manage(user)))


def require_manage(user):
    if not can_manage(user):
        raise PermissionDenied("Accès réservé aux administrateurs habilités aux communications.")


def require_approve(user):
    if not can_approve(user):
        raise PermissionDenied("Approbation réservée aux responsables habilités.")


def require_send(user):
    if not can_send(user):
        raise PermissionDenied("Envoi collectif réservé aux responsables habilités.")


def require_archive(user):
    if not can_archive(user):
        raise PermissionDenied("Archives de communication inaccessibles.")


def log_event(campaign, kind, actor=None, **detail):
    return CommunicationEvent.objects.create(campaign=campaign, kind=kind, actor=actor, detail=detail)


def normalize_email(value):
    return (value or '').strip().lower()


def validate_recipient_email(value):
    value = (value or '').strip()
    if not value:
        return False, 'Adresse e-mail absente.'
    try:
        validate_email(value)
    except ValidationError:
        return False, 'Adresse e-mail syntaxiquement invalide.'
    return True, ''


def _add_candidate(bucket, user, source):
    if user is None:
        return
    bucket.setdefault(user.pk, {'user': user, 'sources': []})
    if source not in bucket[user.pk]['sources']:
        bucket[user.pk]['sources'].append(source)


def _active_mandates(version):
    today = timezone.localdate()
    return MandatOrganisation.objects.select_related('expert__user', 'poste__organe').filter(
        status='ACTIVE', capacity='ORGANISATION', start_date__lte=today,
        expert__status='ACTIVE', expert__user__is_active=True,
    ).exclude(appointment_reference='').filter(Q(end_date__isnull=True) | Q(end_date__gte=today))


def _audience_version(campaign):
    return current_organisation_version()


def resolve_audience(campaign):
    audience = campaign.audience or {}
    version = _audience_version(campaign)
    candidates = {}
    warnings = []
    excluded = []

    if audience.get('all_eligible_experts'):
        for expert in Expert.objects.select_related('user', 'structure').filter(status='ACTIVE', user__is_active=True):
            _add_candidate(candidates, expert.user, 'Tous les experts actifs')

    selected_sc_ids = [int(v) for v in audience.get('sc_ids') or [] if str(v).isdigit()]
    selected_gt_ids = [int(v) for v in audience.get('gt_ids') or [] if str(v).isdigit()]
    if selected_sc_ids or selected_gt_ids:
        if not version:
            warnings.append("Aucune version d'organisation courante : les SC/GT sélectionnés ont été ignorés.")
        else:
            scs = Organe.objects.filter(pk__in=selected_sc_ids, version=version, type='SC', status__in=VALID_ORGANE_STATUSES)
            for sc in scs:
                for user in target_recipients(sc):
                    _add_candidate(candidates, user, f'SC {sc.code}')
            gts = GroupeCible.objects.select_related('sc').filter(pk__in=selected_gt_ids, sc__version=version, sc__status__in=VALID_ORGANE_STATUSES)
            for gt in gts:
                for user in target_recipients(gt.sc, gt):
                    _add_candidate(candidates, user, f'GT {gt.code}')

    if audience.get('include_st_coordination'):
        if version:
            for mandate in _active_mandates(version).filter(poste__organe__version=version, poste__organe__type__in=('ST', 'ST_POLE'), poste__status__in=VALID_ORGANE_STATUSES).exclude(poste__st_sub_role=''):
                _add_candidate(candidates, mandate.expert.user, 'Coordination ST')
        else:
            warnings.append("Aucune version d'organisation courante : la coordination ST a été ignorée.")

    for role in audience.get('role_codes') or []:
        if role == 'MINISTER':
            for user in User.objects.filter(is_minister=True, is_active=True):
                _add_candidate(candidates, user, ROLE_LABELS[role])
        elif role == 'CTC':
            for user in User.objects.filter(is_ctc_staff=True, is_active=True):
                _add_candidate(candidates, user, ROLE_LABELS[role])
        elif role == 'COPIL':
            if version:
                for mandate in _active_mandates(version).filter(poste__organe__version=version, poste__organe__type='COPIL', poste__status__in=VALID_ORGANE_STATUSES):
                    _add_candidate(candidates, mandate.expert.user, ROLE_LABELS[role])
        elif role == 'ST':
            if version:
                for mandate in _active_mandates(version).filter(poste__organe__version=version, poste__organe__type__in=('ST', 'ST_POLE'), poste__status__in=VALID_ORGANE_STATUSES).exclude(poste__st_sub_role=''):
                    _add_candidate(candidates, mandate.expert.user, ROLE_LABELS[role])
        elif role == 'CONSOLE':
            from apps.dashboard.console_permissions import console_group_name

            for user in User.objects.filter(groups__name=console_group_name(), is_active=True).distinct():
                _add_candidate(candidates, user, ROLE_LABELS[role])

    manual_entries = audience.get('manual_entries') or []
    for entry in manual_entries:
        text = str(entry).strip()
        if not text:
            continue
        user = None
        if text.isdigit():
            user = User.objects.filter(pk=int(text), is_active=True).first()
        elif '@' in text:
            user = User.objects.filter(email__iexact=text, is_active=True).first()
        if user is None:
            excluded.append({'name': text, 'email': text if '@' in text else '', 'reason': 'Utilisateur introuvable ou inactif.', 'source': 'Sélection manuelle'})
            continue
        _add_candidate(candidates, user, 'Sélection manuelle')

    retained = []
    seen_emails = {}
    for user_id, item in sorted(candidates.items()):
        user = item['user']
        source = ', '.join(item['sources'])
        if not user.is_active:
            excluded.append({'name': user.get_full_name() or user.username, 'email': user.email, 'reason': 'Compte inactif.', 'source': source})
            continue
        email = (user.email or '').strip()
        valid, reason = validate_recipient_email(email)
        key = normalize_email(email)
        if valid and key in seen_emails:
            excluded.append({
                'name': user.get_full_name() or user.username,
                'email': email,
                'reason': f"Adresse déjà retenue pour {seen_emails[key]}.",
                'source': source,
            })
            continue
        if valid:
            seen_emails[key] = user.get_full_name() or user.username
        elif email:
            warnings.append(f"Adresse invalide pour {user.get_full_name() or user.username} : la notification interne reste disponible.")
        retained.append({
            'user_id': user.pk,
            'name': user.get_full_name() or user.username,
            'email': email,
            'email_valid': valid,
            'email_warning': reason,
            'source': source,
        })

    report = {
        'generated_at': timezone.now().isoformat(),
        'version': version.code if version else '',
        'retained_count': len(retained),
        'excluded_count': len(excluded),
        'warning_count': len(warnings),
        'retained': retained[:2000],
        'excluded': excluded[:2000],
        'warnings': warnings[:200],
    }
    return report


@transaction.atomic
def build_campaign_recipients(campaign, actor, reload=True):
    if campaign.status in (CommunicationCampaign.Status.QUEUED, CommunicationCampaign.Status.SENDING, CommunicationCampaign.Status.SENT, CommunicationCampaign.Status.PARTIAL):
        raise ValidationError('Les destinataires ne peuvent plus être recalculés après le lancement de l’envoi.')
    report = resolve_audience(campaign)
    campaign.organisation_version = _audience_version(campaign)
    campaign.audience_report = report
    campaign.save(update_fields=['organisation_version', 'audience_report', 'updated_at'])
    campaign.recipients.all().delete()
    rows = []
    for item in report['retained']:
        rows.append(CommunicationRecipient(
            campaign=campaign,
            user_id=item['user_id'],
            name=item['name'],
            email=item['email'],
            source=item['source'],
            status=CommunicationRecipient.Status.PENDING,
        ))
    CommunicationRecipient.objects.bulk_create(rows)
    log_event(campaign, 'AUDIENCE_BUILT', actor, retained=len(rows), excluded=report['excluded_count'])
    return report


def recipient_counts(campaign):
    values = campaign.recipients.values('status').annotate(total=Count('pk'))
    counts = {row['status']: row['total'] for row in values}
    total = sum(counts.values())
    counts['TOTAL'] = total
    return counts


def get_template_defaults(campaign):
    if not campaign.template_id:
        return ''
    return campaign.template.html_body or ''


def personalize(text, recipient=None):
    if not text:
        return ''
    user = recipient.user if recipient else None
    names = {
        'nom': (user.last_name if user else '') or (recipient.name.split(' ')[-1] if recipient and recipient.name else ''),
        'prenom': (user.first_name if user else '') or '',
        'nom_complet': (user.get_full_name() if user else '') or (recipient.name if recipient else ''),
        'email': (recipient.email if recipient else '') or '',
        'organisation': '',
    }
    if user:
        expert = Expert.objects.select_related('structure').filter(user=user).first()
        if expert and expert.structure:
            names['organisation'] = expert.structure.name
    result = text
    for key, value in names.items():
        result = result.replace('{{ ' + key + ' }}', escape(str(value))).replace('{{' + key + '}}', escape(str(value)))
    return result


def plain_text_from_html(html):
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html or '', flags=re.I | re.S)
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
    text = re.sub(r'</p\s*>', '\n\n', text, flags=re.I)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    import html as html_module

    return html_module.unescape(text).strip()


def email_content(campaign, recipient=None):
    subject = personalize(campaign.sent_subject or campaign.subject, recipient)
    body_html = personalize(campaign.sent_body_html if campaign.sent_snapshot_at else campaign.body_html, recipient)
    if not body_html:
        body_html = '<p>' + escape(personalize(campaign.sent_body_text if campaign.sent_snapshot_at else campaign.body_text, recipient)).replace('\n', '<br>') + '</p>'
    text = personalize(campaign.sent_body_text if campaign.sent_snapshot_at else campaign.body_text, recipient)
    if not text:
        text = plain_text_from_html(body_html)
    html = render_to_string('messaging/emails/communication.html', {
        'campaign': campaign,
        'recipient': recipient,
        'content': body_html,
        'subject': subject,
    })
    return subject, text, html


def _next_version_number(campaign):
    last = campaign.versions.order_by('-version_number').values_list('version_number', flat=True).first()
    return (last or 0) + 1


def create_version(campaign, actor, note=''):
    return CommunicationVersion.objects.create(
        campaign=campaign,
        version_number=_next_version_number(campaign),
        title=campaign.title,
        subject=campaign.subject,
        body_html=campaign.body_html,
        body_text=campaign.body_text,
        change_note=note,
        created_by=actor,
        updated_by=actor,
    )


def ensure_current_version(campaign, actor, note=''):
    latest = campaign.versions.order_by('-version_number').first()
    if latest and (latest.title, latest.subject, latest.body_html, latest.body_text) == (campaign.title, campaign.subject, campaign.body_html, campaign.body_text):
        return latest
    return create_version(campaign, actor, note)


def ensure_official_number(campaign, actor=None):
    if not campaign.is_official or campaign.official_communique_id:
        return campaign.official_communique
    today = timezone.localdate()
    communique = CommuniqueOfficiel.objects.create(
        date_communique=today,
        objet=(campaign.subject or campaign.title)[:300],
        statut=CommuniqueOfficiel.STATUS_DRAFT,
        notes=f"Créé depuis le centre de communication ({campaign.reference}).",
        created_by=actor,
        updated_by=actor,
    )
    campaign.official_communique = communique
    campaign.save(update_fields=['official_communique', 'updated_at'])
    log_event(campaign, 'OFFICIAL_NUMBER_ASSIGNED', actor, numero=communique.numero)
    return communique


def _validate_content(campaign):
    if not (campaign.title or '').strip():
        raise ValidationError('Le titre est obligatoire.')
    if not (campaign.subject or '').strip():
        raise ValidationError('L’objet est obligatoire.')
    if not (campaign.body_html or '').strip() and not (campaign.body_text or '').strip() and not campaign.attachments.exists():
        raise ValidationError('Un contenu HTML, un texte ou une pièce jointe est obligatoire.')
    if len(campaign.subject) > 250:
        raise ValidationError('L’objet ne peut pas dépasser 250 caractères.')


@transaction.atomic
def submit_for_approval(campaign, actor, note=''):
    require_manage(actor)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        raise ValidationError('Seul un brouillon peut être soumis à approbation.')
    _validate_content(campaign)
    build_campaign_recipients(campaign, actor, reload=False)
    if not campaign.recipients.exists():
        raise ValidationError('Aucun destinataire retenu : l’envoi ne peut pas être soumis.')
    version = ensure_current_version(campaign, actor, note or 'Soumission à approbation')
    campaign.status = CommunicationCampaign.Status.PENDING_APPROVAL
    campaign.submitted_at = timezone.now()
    campaign.submitted_by = actor
    campaign.save(update_fields=['status', 'submitted_at', 'submitted_by', 'updated_at'])
    log_event(campaign, 'SUBMITTED', actor, version=version.version_number, note=note)
    return campaign


@transaction.atomic
def approve(campaign, actor, comment=''):
    require_approve(actor)
    if campaign.status != CommunicationCampaign.Status.PENDING_APPROVAL:
        raise ValidationError('Cette communication n’est pas en attente d’approbation.')
    if campaign.created_by_id == actor.pk and not actor.is_superuser:
        raise PermissionDenied('L’auteur ne peut pas approuver sa propre communication.')
    ensure_official_number(campaign, actor)
    campaign.status = CommunicationCampaign.Status.APPROVED
    campaign.approved_at = timezone.now()
    campaign.approved_by = actor
    campaign.save(update_fields=['status', 'approved_at', 'approved_by', 'updated_at'])
    log_event(campaign, 'APPROVED', actor, comment=comment)
    return campaign


@transaction.atomic
def reject(campaign, actor, comment=''):
    require_approve(actor)
    if campaign.status != CommunicationCampaign.Status.PENDING_APPROVAL:
        raise ValidationError('Cette communication n’est pas en attente d’approbation.')
    campaign.status = CommunicationCampaign.Status.DRAFT
    campaign.submitted_at = None
    campaign.last_error = comment[:2000] if comment else 'Communication renvoyée en brouillon.'
    campaign.save(update_fields=['status', 'submitted_at', 'last_error', 'updated_at'])
    log_event(campaign, 'REJECTED', actor, comment=comment)
    return campaign


def attachment_manifest(campaign):
    return [
        {
            'pk': item.pk,
            'filename': item.original_filename,
            'mime': item.mime,
            'size': item.size,
            'sha256': item.sha256,
        }
        for item in campaign.attachments.all()
    ]


@transaction.atomic
def send_campaign(campaign, actor, confirm=False):
    require_manage(actor)
    require_send(actor)
    if not confirm:
        raise ValidationError('Confirmation explicite obligatoire avant tout envoi collectif.')
    if campaign.status in (CommunicationCampaign.Status.QUEUED, CommunicationCampaign.Status.SENDING, CommunicationCampaign.Status.SENT, CommunicationCampaign.Status.PARTIAL):
        raise ValidationError('Cette communication a déjà été lancée ; consultez son suivi.')
    if campaign.requires_approval and campaign.status != CommunicationCampaign.Status.APPROVED:
        raise ValidationError('Cette communication doit être approuvée avant son envoi.')
    if not campaign.requires_approval and campaign.status not in (CommunicationCampaign.Status.DRAFT, CommunicationCampaign.Status.APPROVED):
        raise ValidationError('Statut incompatible avec un envoi.')
    writable()
    _validate_content(campaign)
    build_campaign_recipients(campaign, actor, reload=False)
    if not campaign.recipients.exists():
        raise ValidationError('Aucun destinataire retenu : aucun envoi effectué.')
    ensure_official_number(campaign, actor)
    version = ensure_current_version(campaign, actor, 'Version effectivement envoyée')
    campaign.full_clean()
    campaign.sent_subject = campaign.subject
    campaign.sent_body_html = campaign.body_html
    campaign.sent_body_text = campaign.body_text
    campaign.sent_snapshot_at = timezone.now()
    campaign.sent_version = version
    campaign.sent_attachment_manifest = attachment_manifest(campaign)
    campaign.status = CommunicationCampaign.Status.QUEUED
    campaign.queued_at = timezone.now()
    campaign.sent_by = actor
    campaign.last_error = ''
    campaign.save()
    notifications = [
        Notification(
            user=recipient.user,
            title=campaign.sent_subject,
            body=(campaign.sent_body_text or plain_text_from_html(campaign.sent_body_html))[:300] or 'Communication institutionnelle.',
            notification_type='MESSAGE',
            priority='NORMAL',
            data={'kind': 'communication_campaign', 'campaign_reference': str(campaign.reference), 'campaign_id': campaign.pk},
        )
        for recipient in campaign.recipients.select_related('user') if recipient.user_id
    ]
    Notification.objects.bulk_create(notifications)
    log_event(campaign, 'QUEUED', actor, version=version.version_number, recipients=campaign.recipients.count())
    from .tasks import deliver_communication_emails

    reference = campaign.pk
    transaction.on_commit(lambda: deliver_communication_emails.delay(reference) if hasattr(deliver_communication_emails, 'delay') else deliver_communication_emails(reference))
    return campaign


def _send_one(recipient, campaign):
    from django.core.mail import EmailMultiAlternatives

    if not recipient.email:
        return 'SKIPPED', 'Adresse e-mail absente.'
    valid, reason = validate_recipient_email(recipient.email)
    if not valid:
        return 'SKIPPED', reason
    subject, text, html = email_content(campaign, recipient)
    message = EmailMultiAlternatives(
        subject=subject,
        body=text or plain_text_from_html(html),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient.email],
    )
    message.attach_alternative(html, 'text/html')
    for attachment in campaign.attachments.all():
        try:
            attachment.file.open('rb')
            message.attach(attachment.original_filename, attachment.file.read(), attachment.mime or 'application/octet-stream')
        finally:
            attachment.file.close()
    message.send(fail_silently=False)
    return 'SENT', ''


def deliver_communication_emails(campaign_id):
    campaign = CommunicationCampaign.objects.filter(pk=campaign_id).first()
    if not campaign:
        return {'status': 'MISSING', 'sent': 0, 'failed': 0}
    if campaign.sent_version_id is None:
        return {'status': 'NOT_SNAPSHOTTED', 'sent': 0, 'failed': 0}
    campaign.status = CommunicationCampaign.Status.SENDING
    campaign.save(update_fields=['status', 'updated_at'])
    sent = failed = skipped = 0
    pending_ids = list(campaign.recipients.filter(status=CommunicationRecipient.Status.PENDING).values_list('pk', flat=True))
    for recipient_id in pending_ids:
        with transaction.atomic():
            recipient = CommunicationRecipient.objects.select_for_update().filter(pk=recipient_id).first()
            if not recipient or recipient.status != CommunicationRecipient.Status.PENDING:
                continue
            recipient.status = CommunicationRecipient.Status.SENDING
            recipient.attempts += 1
            recipient.save(update_fields=['status', 'attempts', 'updated_at'])
            attempt = CommunicationDeliveryAttempt.objects.create(
                recipient=recipient,
                number=recipient.attempts,
                outcome='PENDING',
                started_at=timezone.now(),
            )
            try:
                outcome, error = _send_one(recipient, campaign)
            except Exception as exc:
                outcome, error = 'FAILED', str(exc)[:2000]
            attempt.outcome = outcome
            attempt.error = error
            attempt.finished_at = timezone.now()
            attempt.save(update_fields=['outcome', 'error', 'finished_at'])
            if outcome == 'SENT':
                sent += 1
                recipient.status = CommunicationRecipient.Status.SENT
                recipient.sent_at = timezone.now()
                recipient.reason = ''
            elif outcome == 'SKIPPED':
                skipped += 1
                recipient.status = CommunicationRecipient.Status.SKIPPED
                recipient.reason = error
            else:
                failed += 1
                recipient.status = CommunicationRecipient.Status.FAILED
                recipient.reason = error
            recipient.save(update_fields=['status', 'sent_at', 'reason', 'updated_at'])
    counts = recipient_counts(campaign)
    if counts.get(CommunicationRecipient.Status.PENDING, 0):
        final = CommunicationCampaign.Status.SENDING
    elif sent and not failed:
        final = CommunicationCampaign.Status.SENT
    elif sent and failed:
        final = CommunicationCampaign.Status.PARTIAL
    elif failed:
        final = CommunicationCampaign.Status.FAILED
    else:
        final = CommunicationCampaign.Status.PARTIAL
    update = {'status': final, 'updated_at': timezone.now()}
    if final in (CommunicationCampaign.Status.SENT, CommunicationCampaign.Status.PARTIAL, CommunicationCampaign.Status.FAILED):
        update['sent_at'] = timezone.now()
    if final == CommunicationCampaign.Status.FAILED:
        update['last_error'] = 'Aucun e-mail n’a été accepté par le fournisseur.'
    CommunicationCampaign.objects.filter(pk=campaign.pk).update(**update)
    log_event(campaign, 'DELIVERY_RESULT', sent=sent, failed=failed, skipped=skipped, final_status=final)
    return {'status': final, 'sent': sent, 'failed': failed, 'skipped': skipped}


@transaction.atomic
def retry_failed(campaign, actor):
    require_manage(actor)
    require_send(actor)
    if campaign.status not in (CommunicationCampaign.Status.PARTIAL, CommunicationCampaign.Status.FAILED):
        raise ValidationError('Seule une communication partiellement envoyée ou en échec peut être relancée.')
    ids = list(campaign.recipients.filter(status=CommunicationRecipient.Status.FAILED).values_list('pk', flat=True))
    if not ids:
        raise ValidationError('Aucun destinataire en échec à relancer.')
    CommunicationRecipient.objects.filter(pk__in=ids).update(status=CommunicationRecipient.Status.PENDING, reason='')
    campaign.status = CommunicationCampaign.Status.QUEUED
    campaign.last_error = ''
    campaign.save(update_fields=['status', 'last_error', 'updated_at'])
    log_event(campaign, 'RETRY_QUEUED', actor, recipients=len(ids))
    from .tasks import deliver_communication_emails

    pk = campaign.pk
    transaction.on_commit(lambda: deliver_communication_emails.delay(pk) if hasattr(deliver_communication_emails, 'delay') else deliver_communication_emails(pk))
    return len(ids)


def allowed_test_email(campaign, actor, email):
    email = (email or '').strip()
    valid, reason = validate_recipient_email(email)
    if not valid:
        raise ValidationError(reason)
    configured = [item.strip().lower() for item in getattr(settings, 'COMMUNICATION_TEST_EMAILS', '').split(',') if item.strip()]
    own = (actor.email or '').strip().lower()
    if email.lower() not in configured and email.lower() != own and not settings.DEBUG:
        raise ValidationError('L’envoi de test est limité à une adresse interne autorisée.')
    return email


@transaction.atomic
def send_test(campaign, actor, email):
    require_manage(actor)
    _validate_content(campaign)
    address = allowed_test_email(campaign, actor, email)
    subject, text, html = email_content(campaign)
    message = EmailMultiAlternatives(
        subject=f"[TEST] {subject}"[:250],
        body=text or plain_text_from_html(html),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[address],
    )
    message.attach_alternative(html, 'text/html')
    for attachment in campaign.attachments.all():
        try:
            attachment.file.open('rb')
            message.attach(attachment.original_filename, attachment.file.read(), attachment.mime or 'application/octet-stream')
        finally:
            attachment.file.close()
    message.send(fail_silently=False)
    campaign.test_email = address
    campaign.test_sent_at = timezone.now()
    campaign.save(update_fields=['test_email', 'test_sent_at', 'updated_at'])
    log_event(campaign, 'TEST_SENT', actor, email=address)
    return address


def add_attachment(campaign, upload, actor):
    require_manage(actor)
    if campaign.status in (CommunicationCampaign.Status.QUEUED, CommunicationCampaign.Status.SENDING, CommunicationCampaign.Status.SENT, CommunicationCampaign.Status.PARTIAL):
        raise ValidationError('Les pièces jointes sont figées après le lancement de l’envoi.')
    metadata = file_metadata(upload)
    attachment = CommunicationAttachment(
        campaign=campaign,
        original_filename=metadata['name'],
        mime=metadata['mime'],
        size=metadata['size'],
        sha256=metadata['sha256'],
        uploaded_by=actor,
        created_by=actor,
        updated_by=actor,
    )
    attachment.file.save(metadata['name'], upload, save=False)
    attachment.save()
    log_event(campaign, 'ATTACHMENT_ADDED', actor, filename=metadata['name'], sha256=metadata['sha256'])
    return attachment


def delete_attachment(attachment, actor):
    require_manage(actor)
    campaign = attachment.campaign
    if campaign.status in (CommunicationCampaign.Status.QUEUED, CommunicationCampaign.Status.SENDING, CommunicationCampaign.Status.SENT, CommunicationCampaign.Status.PARTIAL):
        raise ValidationError('Les pièces jointes sont figées après le lancement de l’envoi.')
    filename = attachment.original_filename
    attachment.file.delete(save=False)
    attachment.delete()
    log_event(campaign, 'ATTACHMENT_REMOVED', actor, filename=filename)


def archive_queryset(user, params=None):
    require_archive(user)
    params = params or {}
    qs = CommunicationCampaign.objects.filter(status__in=ARCHIVE_STATUSES).select_related('created_by', 'official_communique').prefetch_related('recipients')
    term = (params.get('q') or '').strip()
    if term:
        qs = qs.filter(
            Q(title__icontains=term) | Q(subject__icontains=term) | Q(sent_subject__icontains=term) |
            Q(sender_name__icontains=term) | Q(official_communique__numero__icontains=term) |
            Q(recipients__name__icontains=term) | Q(recipients__email__icontains=term)
        ).distinct()
    kind = (params.get('kind') or '').strip()
    if kind:
        qs = qs.filter(kind=kind)
    date_from = (params.get('from') or '').strip()
    date_to = (params.get('to') or '').strip()
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)
    return qs.order_by('-created_at')


def export_archive_csv(campaigns, response):
    writer = csv.writer(response)
    writer.writerow(['Référence', 'Type', 'Numéro officiel', 'Titre', 'Objet envoyé', 'Auteur', 'Statut', 'Créée le', 'Envoyée le', 'Retenus', 'Envoyés', 'Échecs', 'Ignorés'])
    for campaign in campaigns:
        counts = recipient_counts(campaign)
        writer.writerow([
            campaign.reference,
            campaign.get_kind_display(),
            campaign.official_number_label,
            campaign.title,
            campaign.sent_subject or campaign.subject,
            campaign.sender_name,
            campaign.get_status_display(),
            campaign.created_at.isoformat() if campaign.created_at else '',
            campaign.sent_at.isoformat() if campaign.sent_at else '',
            counts.get('TOTAL', 0),
            counts.get(CommunicationRecipient.Status.SENT, 0),
            counts.get(CommunicationRecipient.Status.FAILED, 0),
            counts.get(CommunicationRecipient.Status.SKIPPED, 0),
        ])
    return response


def dashboard_counts(user):
    require_archive(user)
    qs = CommunicationCampaign.objects.all()
    return {
        'draft': qs.filter(status=CommunicationCampaign.Status.DRAFT).count(),
        'pending': qs.filter(status=CommunicationCampaign.Status.PENDING_APPROVAL).count(),
        'approved': qs.filter(status=CommunicationCampaign.Status.APPROVED).count(),
        'queued': qs.filter(status__in=(CommunicationCampaign.Status.QUEUED, CommunicationCampaign.Status.SENDING)).count(),
        'sent': qs.filter(status=CommunicationCampaign.Status.SENT).count(),
        'failed': qs.filter(status__in=(CommunicationCampaign.Status.FAILED, CommunicationCampaign.Status.PARTIAL)).count(),
    }
