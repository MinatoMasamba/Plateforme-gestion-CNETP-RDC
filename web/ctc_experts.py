"""Consultation en lecture seule des experts, affectations et traçabilité depuis la CTC.

Réutilise exclusivement les modèles et services existants. Aucune écriture,
aucune donnée inventée. Le référentiel Phoenix n'est pas présenté comme actif :
son statut est conservé et affiché tel quel.
"""
from collections import defaultdict

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.core.models import AuditLog
from apps.experts.models import Expert, ProfileUpdate
from apps.governance.activity_supervision import activity_access_for
from apps.governance.models import (
    ActivitySession, AffectationSousCommission, ChoixOrganisationExpert,
    OrganisationVersion, Organe,
)
from apps.governance.phoenix_runtime import current_organisation_version
from apps.norms.models import NormeVersion

AFFECTATION_LABELS = {
    'validée': 'Affectation enregistrée',
    'à examiner': 'Affectation proposée',
    'choix': "Choix exprimé par l'expert",
    'aucune': 'Non affectée',
}


def directory_version():
    version = current_organisation_version()
    if version and version.status in (OrganisationVersion.Status.ACTIVE, OrganisationVersion.Status.VALIDATED):
        return version
    return (
        OrganisationVersion.objects.filter(
            code='reorganisation-2026-10-15',
            status__in=(OrganisationVersion.Status.PROPOSED, OrganisationVersion.Status.VALIDATED),
        ).first()
        or version
    )


def directory_assignments(version, expert_ids):
    today = timezone.localdate()
    return (
        AffectationSousCommission.objects.filter(
            version=version, expert_id__in=expert_ids,
            status__in=(AffectationSousCommission.Status.MIGRATED, AffectationSousCommission.Status.REVIEW),
        )
        .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=today))
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=today))
        .select_related('sc', 'gt')
        .order_by('-is_primary', 'sc__code', 'pk')
    )


def describe_affectation(assignments, choices):
    migrated = [row for row in assignments if row.status == AffectationSousCommission.Status.MIGRATED and row.sc_id]
    review = [row for row in assignments if row.status == AffectationSousCommission.Status.REVIEW]
    if migrated:
        state, entry = 'validée', migrated[0]
    elif review:
        state, entry = 'à examiner', next((row for row in review if row.sc_id), review[0])
    elif choices:
        state, entry = 'choix', choices[0]
    else:
        state, entry = 'aucune', None
    sc = entry.sc if entry else None
    group = (entry.groupe if state == 'choix' else entry.gt) if entry else None
    return {
        'affectation': state, 'affectation_label': AFFECTATION_LABELS[state],
        'sc_code': sc.code if sc else None, 'sc_name': (sc.official_name or sc.name) if sc else None,
        'group': group, 'primary': bool(state == 'validée' and entry.is_primary),
    }


def directory_structure(expert):
    structure = expert.structure
    if structure and structure.name.strip().casefold() != 'default structure':
        return structure
    return None


def _completeness(expert):
    """État documentaire simple, dérivé des champs déjà enregistrés."""
    missing = []
    if not expert.cv:
        missing.append('CV')
    if not (expert.specialties or '').strip():
        missing.append('domaine de compétence')
    if not (expert.user.phone or '').strip():
        missing.append('téléphone')
    if not (expert.user.email or '').strip():
        missing.append('email')
    return missing


def build_expert_directory(expert):
    """Annuaire des experts (lecture seule) + effectifs et postes des SC."""
    access = activity_access_for(expert.user)
    version = directory_version()
    today = timezone.localdate()

    experts = list(
        Expert.objects.select_related('user', 'structure')
        .filter(user__is_active=True)
        .order_by('user__last_name', 'user__first_name')
    )
    expert_ids = [item.pk for item in experts]
    user_ids = [item.user_id for item in experts]

    assignments = defaultdict(list)
    members_by_sc = defaultdict(set)
    for row in directory_assignments(version, expert_ids):
        assignments[row.expert_id].append(row)
        if row.status == AffectationSousCommission.Status.MIGRATED and row.sc_id:
            members_by_sc[row.sc_id].add(row.expert_id)

    choices = defaultdict(list)
    for row in ChoixOrganisationExpert.objects.filter(
        version=version, expert_id__in=expert_ids,
    ).select_related('sc', 'groupe'):
        choices[row.expert_id].append(row)

    profile_map = {
        row.expert_id: row for row in ProfileUpdate.objects.filter(expert_id__in=expert_ids)
    }

    session_map = {
        row['user_id']: row
        for row in ActivitySession.objects.filter(user_id__in=user_ids)
        .values('user_id').annotate(seconds=Sum('active_seconds'), n=Count('id'))
    }
    edition_map = {
        row['version_author_id']: row['editions']
        for row in NormeVersion.all_objects.filter(version_author_id__in=user_ids)
        .values('version_author_id').annotate(editions=Count('id'))
    }

    rows = []
    complete = incomplete = without_login = 0
    for item in experts:
        affectation = describe_affectation(assignments[item.pk], choices[item.pk])
        structure = directory_structure(item)
        missing = _completeness(item)
        profile = profile_map.get(item.pk)
        if missing:
            incomplete += 1
        else:
            complete += 1
        if item.user.last_login is None:
            without_login += 1

        session = session_map.get(item.user_id, {})
        rows.append({
            'id': item.pk, 'name': item.full_name or item.user.username,
            'email': item.user.email, 'structure': structure.acronym if structure else '',
            'structure_name': structure.name if structure else '',
            **affectation,
            'missing': missing,
            'complete': not missing,
            'profile_status': profile.get_status_display() if profile else 'Aucun dossier de mise à jour',
            'last_login': item.user.last_login,
            'minutes': (session.get('seconds') or 0) // 60,
            'editions': edition_map.get(item.user_id, 0),
        })

    # Effectifs et postes des sept sous-commissions.
    scs = []
    for sc in (
        Organe.objects.filter(version=version, type=Organe.Type.SC)
        .annotate(gt_count=Count('groupes')).prefetch_related('postes__mandates__expert__user').order_by('code')
    ):
        post_rows = []
        for post in sorted(sc.postes.all(), key=lambda item: item.code):
            mandate = next((m for m in post.mandates.all()
                            if m.status == 'ACTIVE' and m.capacity == 'ORGANISATION'
                            and (not m.start_date or m.start_date <= today)
                            and (not m.end_date or m.end_date >= today)), None)
            post_rows.append({
                'title': post.title or post.code,
                'holder': mandate.expert.full_name if mandate else None,
            })
        scs.append({
            'code': sc.code, 'name': sc.official_name or sc.name,
            'experts': len(members_by_sc[sc.pk]), 'gt_count': sc.gt_count,
            'posts': post_rows,
            'vacant': sum(1 for p in post_rows if p['holder'] is None),
        })

    return {
        'rows': rows,
        'total': len(rows),
        'complete': complete,
        'incomplete': incomplete,
        'without_login': without_login,
        'scs': scs,
        'referential': {'code': version.code, 'status': version.get_status_display(), 'is_active': version.status == 'ACTIVE'} if version else None,
        'can_view_contributions': access.get('can_view_contributions', False),
    }


def build_traceability(expert, limit=60):
    """Journal CTC/CTM en lecture seule, limité aux événements pertinents."""
    from apps.governance.phoenix_runtime import active_st_mandate
    from apps.governance.st_matrix import mandate_capabilities
    mandate = active_st_mandate(expert)
    capabilities = mandate_capabilities(mandate)
    logs = AuditLog.objects.filter(changes__scope__in=['ctc', 'ctm'])
    if capabilities:
        from apps.governance.st_permissions import visible_st_journal
        journal = visible_st_journal(mandate).select_related('actor', 'mandate__poste').order_by('-created_at', '-pk')[:limit]
        entries = [{
            'id': f'st-{entry.pk}', 'timestamp': entry.created_at,
            'actor': entry.actor_name or 'Auteur non enregistré',
            'action': entry.operation, 'object': entry.target,
            'reference': entry.reason, 'title': '', 'channel': 'Secrétariat technique',
            'model': 'JournalMigration',
        } for entry in journal]
        # Lecture croisée A.9 : les actions des autres postes dans le périmètre
        # d'audit sont visibles, les siennes restent dans l'historique personnel.
        from apps.governance.st_spaces import audit_scope_for
        scopes = audit_scope_for(mandate.poste)
        cross_logs = (
            AuditLog.objects.filter(changes__scope__in=scopes)
            .exclude(user=expert.user)
            .select_related('user')
            .order_by('-timestamp', '-pk')[:limit]
        )
        entries.extend({
            'id': f'log-{log.pk}', 'timestamp': log.timestamp,
            'actor': (log.user.get_full_name() or log.user.username) if log.user else 'Auteur non enregistré',
            'action': log.get_action_display(), 'object': log.object_repr,
            'reference': (log.changes or {}).get('reference', ''),
            'title': '', 'channel': 'Audit croisé', 'model': log.content_type,
        } for log in cross_logs)
        # Les anciens journaux sans mandat attesté restent personnels. Ne pas
        # reconstituer une habilitation historique à partir d'un poste actuel.
        own_logs = AuditLog.objects.filter(user=expert.user).order_by('-timestamp', '-pk')[:limit]
        entries.extend({
            'id': f'log-{log.pk}', 'timestamp': log.timestamp,
            'actor': expert.full_name, 'action': log.get_action_display(),
            'object': log.object_repr, 'reference': (log.changes or {}).get('reference', ''),
            'title': '', 'channel': 'Historique personnel', 'model': log.content_type,
        } for log in own_logs)
        return sorted(entries, key=lambda row: row['timestamp'], reverse=True)[:limit]
    logs = logs.select_related('user').order_by('-timestamp', '-pk')[:limit]
    rows = []
    for log in logs:
        meta = log.changes or {}
        rows.append({
            'id': log.pk, 'timestamp': log.timestamp,
            'actor': log.user.get_full_name() or log.user.username if log.user else 'Auteur non enregistré',
            'action': log.get_action_display(),
            'object': log.object_repr,
            'reference': meta.get('reference', ''),
            'title': meta.get('title', ''),
            'channel': meta.get('channel', 'Plateforme'),
            'model': log.content_type,
        })
    return rows
