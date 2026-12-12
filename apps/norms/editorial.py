"""Responsabilités du circuit historique ; aucun mandat Phoenix n’est converti."""
from django.db.models import Q
from django.utils import timezone


def current_assignments(expert):
    today = timezone.localdate()
    return expert.governance_affectations.filter(status='ACTIVE').filter(
        Q(effective_from__isnull=True) | Q(effective_from__lte=today),
    ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=today))


def editorial_capabilities(user, norme):
    from django.conf import settings
    result = dict(can_write=False, can_submit_note=False, can_read_notes=False,
                  can_review_notes=False, can_prepare_report=False, can_follow_up=False,
                  can_use_inea=bool(getattr(settings, 'INEA_ENABLED', False)))
    if not user or not user.is_authenticated or not user.is_active or norme.circuit_version != 'LEGACY':
        return result
    from apps.governance.temporary_sc import operational
    if not operational(norme.ctm):
        return result
    expert = getattr(user, 'expert_profile', None)
    active = bool(expert and expert.status == 'ACTIVE')
    group, sc = norme.wg, norme.ctm
    secretary = bool(active and group and group.secretary_id == expert.pk)
    group_bureau = bool(active and group and expert.pk in (group.secretary_id, group.president_id, group.rapporteur_id))
    sc_bureau = bool(active and sc and expert.pk in (sc.secretary_id, sc.scientific_president_id, sc.rapporteur_id))
    member = bool(active and norme.wg_id and current_assignments(expert).filter(ctm_id=norme.ctm_id, wg_id=norme.wg_id).exists())
    open_for_notes = norme.status not in ('PUBLISHED', 'ARCHIVED')
    drafting = norme.status in ('DRAFT', 'INTERNAL_REVIEW', 'CTM_REVIEW')
    from api.v1.permissions import is_ctc_coordinator
    oversight = bool(user.is_superuser or user.is_staff or is_ctc_coordinator(user))
    result.update(
        can_write=secretary and drafting,
        can_submit_note=(member or group_bureau or sc_bureau) and open_for_notes,
        can_read_notes=member or group_bureau or sc_bureau or oversight,
        can_review_notes=secretary and open_for_notes,
        can_prepare_report=secretary or bool(active and (
            (group and group.rapporteur_id == expert.pk) or (sc and sc.rapporteur_id == expert.pk))),
        can_follow_up=group_bureau or sc_bureau or oversight,
    )
    return result


def require_secretary(user, norme):
    from rest_framework.exceptions import PermissionDenied
    if not editorial_capabilities(user, norme)['can_write']:
        raise PermissionDenied('La rédaction et la consolidation sont réservées au secrétaire désigné de ce GT, pendant la phase de rédaction.')


def lock_operational_scope(norme):
    """Partager le verrou de fermeture pour qu’une écriture et l’archive ne se croisent pas."""
    from apps.governance.models import CTM
    from apps.governance.temporary_sc import ensure_operational
    if norme.ctm_id:
        norme.ctm = CTM.objects.select_for_update().get(pk=norme.ctm_id)
        ensure_operational(norme.ctm)
