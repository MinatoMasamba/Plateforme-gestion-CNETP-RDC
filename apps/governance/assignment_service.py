"""Service commun des demandes, décisions et historiques d'affectation."""
import uuid
import logging

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import get_connection, send_mail
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.urls import reverse

from apps.core.models import AuditLog
from apps.experts.models import Expert

from .assignment_models import ExpertAssignmentChange
from .models import Affectation, CTM, WG
from .phoenix_models import (
    AffectationSousCommission, GroupeCible, OrganisationVersion, Organe,
)
from .phoenix_runtime import current_organisation_version

logger = logging.getLogger(__name__)


def _expert_for(user):
    return Expert.objects.filter(user=user).first()


def can_decide_assignment(user, circuit):
    if not (user and user.is_authenticated and user.is_active):
        return False
    if user.is_superuser:
        return True
    if circuit == ExpertAssignmentChange.Circuit.LEGACY:
        return user.is_ctc_staff or user.has_perm(
            'governance.approve_legacy_assignment',
        )
    if circuit == ExpertAssignmentChange.Circuit.PHOENIX:
        return user.has_perm('governance.manage_phoenix') or user.has_perm(
            'governance.approve_phoenix_assignment',
        )
    return False


@transaction.atomic
def request_assignment_change(
    *, expert, requester, circuit, effective_from, reason, evidence_reference='',
    ctm=None, wg=None, version=None, sc=None, gt=None, works=(),
):
    if _expert_for(requester) != expert:
        raise PermissionDenied("L'expert ne peut demander que son propre changement d'affectation.")
    if not reason or not reason.strip():
        raise ValidationError('Le motif de la demande est requis.')
    if not evidence_reference or not evidence_reference.strip():
        raise ValidationError('Une référence de pièce justificative est requise.')

    if circuit == ExpertAssignmentChange.Circuit.LEGACY:
        ctm = CTM.objects.filter(pk=getattr(ctm, 'pk', ctm)).first()
        wg = WG.objects.filter(pk=getattr(wg, 'pk', wg)).first() if wg else None
        if not ctm or (wg and wg.ctm_id != ctm.pk):
            raise ValidationError('La cible LEGACY CTM/WG est invalide.')
        old = Affectation.objects.select_for_update().filter(
            expert=expert, status=Affectation.Status.ACTIVE, is_primary_ctm=True,
        ).select_related('ctm', 'wg').order_by('-is_primary_wg', '-id').first()
        version = sc = gt = None
        old_values = {
            'old_ctm': old.ctm if old else None,
            'old_wg': old.wg if old else None,
        }
    elif circuit == ExpertAssignmentChange.Circuit.PHOENIX:
        version = OrganisationVersion.objects.filter(
            pk=getattr(version, 'pk', version),
        ).first() if version else current_organisation_version()
        sc = Organe.objects.filter(
            pk=getattr(sc, 'pk', sc), type=Organe.Type.SC,
            status__in=['PROPOSED', 'VALIDATED', 'ACTIVE'],
        ).first()
        gt = GroupeCible.objects.filter(
            pk=getattr(gt, 'pk', gt),
        ).select_related('sc').first() if gt else None
        if not version or not sc or sc.version_id != version.pk or (gt and gt.sc_id != sc.pk):
            raise ValidationError('La cible Phoenix SC/GT est invalide.')
        old = AffectationSousCommission.objects.select_for_update().filter(
            expert=expert, version=version, status=AffectationSousCommission.Status.MIGRATED,
            is_primary=True,
        ).select_related('sc', 'gt').order_by('-id').first()
        ctm = wg = None
        old_values = {
            'old_sc': old.sc if old else None,
            'old_gt': old.gt if old else None,
        }
    else:
        raise ValidationError('Circuit d’affectation inconnu.')

    target_filter = Q(
        circuit=circuit, expert=expert, status=ExpertAssignmentChange.Status.PENDING,
    )
    if ExpertAssignmentChange.objects.filter(target_filter).exists():
        raise ValidationError("Une demande d'affectation est déjà en instruction pour cet expert.")

    change = ExpertAssignmentChange(
        circuit=circuit,
        expert=expert,
        requester=requester,
        reason=reason.strip(),
        evidence_reference=evidence_reference.strip(),
        effective_from=effective_from,
        legacy_ctm=ctm,
        legacy_wg=wg,
        phoenix_version=version,
        phoenix_sc=sc,
        phoenix_gt=gt,
        **old_values,
    )
    change.full_clean()
    change.save()
    if works:
        change.works.set(works)
    AuditLog.objects.create(
        user=requester,
        action='CREATE',
        content_type='governance.ExpertAssignmentChange',
        object_id=change.pk,
        object_repr=str(change),
        changes={'circuit': circuit, 'reason': change.reason,
                 'target': _target_snapshot(change)},
    )
    transaction.on_commit(lambda change_id=change.pk: _notify_assignment_reviewers(change_id))
    return change


def _notify_assignment_reviewers(change_id):
    from apps.core.models import User
    from apps.dashboard.console_permissions import has_console_access

    change = ExpertAssignmentChange.objects.select_related(
        'expert__user', 'legacy_ctm', 'legacy_wg', 'phoenix_sc', 'phoenix_gt',
    ).filter(pk=change_id).first()
    if not change:
        return
    recipients = sorted({user.email.strip() for user in User.objects.filter(
        is_active=True,
    ).exclude(email='').prefetch_related('groups', 'user_permissions')
        if user.pk != change.requester_id
        and has_console_access(user)
        and can_decide_assignment(user, change.circuit)
        and user.email.strip()})
    if not recipients:
        return
    target = (f'{change.legacy_ctm} / {change.legacy_wg or "sans WG"}'
              if change.circuit == ExpertAssignmentChange.Circuit.LEGACY
              else f'{change.phoenix_sc} / {change.phoenix_gt or "sans GT"}')
    url = settings.SITE_URL.rstrip('/') + reverse('console:assignment_requests')
    try:
        send_mail(
            subject=f'[CNE-ITP] Demande d’affectation expert #{change.pk}',
            message=(f'Une demande d’affectation attend votre décision.\n\n'
                     f'Expert : {change.expert}\nCircuit : {change.get_circuit_display()}\n'
                     f'CTM/WG ou SC/GT demandé : {target}\n'
                     f'Motif : {change.reason}\nPièce : {change.evidence_reference}\n'
                     f'Date d’effet souhaitée : {change.effective_from:%d/%m/%Y}\n\n'
                     f'Consulter la demande : {url}'),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipients,
            fail_silently=False,
            connection=get_connection(timeout=getattr(settings, 'EMAIL_TIMEOUT', 10)),
        )
    except Exception:
        logger.exception('Échec de notification de la demande d’affectation %s', change_id)


def _target_snapshot(change):
    if change.circuit == ExpertAssignmentChange.Circuit.LEGACY:
        return {'ctm_id': change.legacy_ctm_id, 'wg_id': change.legacy_wg_id}
    return {'version_id': change.phoenix_version_id,
            'sc_id': change.phoenix_sc_id, 'gt_id': change.phoenix_gt_id}


def _audit_decision(change, actor):
    AuditLog.objects.create(
        user=actor,
        action='APPROVE' if change.status == ExpertAssignmentChange.Status.APPROVED else 'REJECT',
        content_type='governance.ExpertAssignmentChange',
        object_id=change.pk,
        object_repr=str(change),
        changes={'circuit': change.circuit, 'target': _target_snapshot(change),
                 'application': change.application, 'reason': change.decision_reason},
    )


@transaction.atomic
def decide_assignment_change(
    *, change, actor, approved, decision_reference='', decision_reason='',
):
    change = ExpertAssignmentChange.objects.select_for_update().select_related(
        'expert__user', 'legacy_ctm', 'legacy_wg', 'phoenix_version',
        'phoenix_sc', 'phoenix_gt',
    ).get(pk=change.pk)
    if change.status != ExpertAssignmentChange.Status.PENDING:
        raise ValidationError("Cette demande a déjà fait l'objet d'une décision.")
    if actor.pk == change.requester_id or actor.pk == change.expert.user_id:
        raise PermissionDenied("L'auteur ne peut pas décider de sa propre demande.")
    if not can_decide_assignment(actor, change.circuit):
        raise PermissionDenied("Rôle de décision incompatible avec le circuit demandé.")

    change.decision_actor = actor
    change.decided_at = timezone.now()
    change.decision_reason = (decision_reason or '').strip()
    if not approved:
        if not change.decision_reason:
            raise ValidationError('Le motif du rejet est requis.')
        change.status = ExpertAssignmentChange.Status.REJECTED
        change.full_clean()
        change.save()
        _audit_decision(change, actor)
        return change

    change.decision_reference = (decision_reference or '').strip()
    if not change.decision_reference:
        raise ValidationError('La référence de la décision est requise.')
    application = {'ended': [], 'created': []}

    if change.circuit == ExpertAssignmentChange.Circuit.LEGACY:
        current = list(Affectation.objects.select_for_update().filter(
            expert=change.expert, status=Affectation.Status.ACTIVE, is_primary_ctm=True,
        ))
        for assignment in current:
            assignment.status = Affectation.Status.ENDED
            assignment.effective_to = change.effective_from
            assignment.full_clean()
            assignment.save(update_fields=['status', 'effective_to', 'updated_at'])
            application['ended'].append(assignment.pk)
        created = Affectation(
            expert=change.expert,
            ctm=change.legacy_ctm,
            wg=change.legacy_wg,
            is_primary_ctm=True,
            is_primary_wg=True,
            status=Affectation.Status.ACTIVE,
            effective_from=change.effective_from,
            created_by=actor,
        )
        created.full_clean()
        created.save()
        application['created'].append(created.pk)
        change.expert.ctm = change.legacy_ctm
        change.expert.save(update_fields=['ctm'])
    else:
        current = list(AffectationSousCommission.objects.select_for_update().filter(
            expert=change.expert, version=change.phoenix_version,
            status=AffectationSousCommission.Status.MIGRATED, is_primary=True,
        ))
        for assignment in current:
            assignment.status = AffectationSousCommission.Status.ENDED
            assignment.effective_to = change.effective_from
            assignment.full_clean()
            assignment.save(update_fields=['status', 'effective_to', 'updated_at'])
            application['ended'].append(assignment.pk)
        source_ctm = change.old_ctm or change.legacy_ctm
        token = uuid.uuid4().hex
        created = AffectationSousCommission(
            version=change.phoenix_version,
            expert=change.expert,
            sc=change.phoenix_sc,
            gt=change.phoenix_gt,
            source_ctm=source_ctm,
            source_key=f'assignment-change:{change.pk}:{token}',
            batch_reference=f'assignment-change:{change.pk}',
            source_kind='ASSIGNMENT_CHANGE',
            status=AffectationSousCommission.Status.MIGRATED,
            is_primary=True,
            migration_reference=change.decision_reference,
            source_database_sha256='0' * 64,
            effective_from=change.effective_from,
            rationale=change.reason,
            source_snapshot={
                'request_id': change.pk,
                'evidence_reference': change.evidence_reference,
                'effective_from': str(change.effective_from),
                'decision_reference': change.decision_reference,
            },
            created_by=actor,
        )
        created.full_clean()
        created.save()
        application['created'].append(created.pk)

    change.application = application
    change.old_effective_to = change.effective_from
    change.status = ExpertAssignmentChange.Status.APPROVED
    change.full_clean()
    change.save()
    _audit_decision(change, actor)
    return change
