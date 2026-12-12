"""Périmètres de convocation issus des désignations et mandats enregistrés."""
from django.db.models import Q
from django.utils import timezone

from apps.governance.models import CTM, WG, ComitePilotage, TechnicalCell
from apps.meetings.models import Reunion


def planning_scope(expert):
    codes = set()
    ctms, groups = CTM.objects.none(), WG.objects.none()
    if expert is None or expert.status != 'ACTIVE' or not expert.user.is_active:
        return {'ctms': ctms, 'groups': groups, 'types': codes, 'global_types': set()}
    from apps.governance.phoenix_runtime import active_st_mandate, current_organisation_version
    from apps.governance.phoenix_models import MandatOrganisation
    from apps.governance.st_operations_models import STAccessPolicy

    user = expert.user
    mandate = active_st_mandate(expert)
    staff = user.is_staff or user.is_superuser or user.is_ctc_staff
    st_coordinator = bool(mandate and mandate.poste.st_sub_role in ('coordonnateur_principal', 'coordonnateur_adjoint'))
    legacy_coordinator = not STAccessPolicy.objects.filter(enabled=True).exists() and TechnicalCell.objects.filter(Q(coordinator=expert) | Q(vice_coordinator=expert)).exists()
    global_types = {code for code, _ in Reunion.TYPE_CHOICES} if staff or st_coordinator or legacy_coordinator else set()
    if mandate and mandate.poste.category in ('POLE_HEAD', 'COORDINATION'):
        global_types.add('CTC')
    if mandate and mandate.poste.code == 'ST-V3-07':
        global_types.update(('CTC', 'CTM', 'WG'))
    if 'CTM' in global_types:
        ctms, groups = CTM.objects.all(), WG.objects.all()
    else:
        ctms = CTM.objects.filter(Q(scientific_president=expert) | Q(secretary=expert) | Q(rapporteur=expert))
        groups = WG.objects.filter(Q(president=expert) | Q(secretary=expert) | Q(rapporteur=expert) | Q(ctm__in=ctms))
    if ctms.exists():
        codes.add('CTM')
    if groups.exists():
        codes.add('WG')
    pilotage = ComitePilotage.objects.filter(Q(president=expert) | Q(vice_president=expert) | Q(secretary=expert) | Q(rapporteur=expert)).exists()
    version = current_organisation_version()
    if not pilotage and version and version.status == 'ACTIVE':
        today = timezone.localdate()
        pilotage = MandatOrganisation.objects.filter(
            expert=expert, status='ACTIVE', capacity='ORGANISATION',
            poste__organe__version=version, poste__organe__type='COPIL',
            poste__category__in=('PRESIDENCY', 'SECRETARIAT'),
        ).filter(Q(start_date__isnull=True) | Q(start_date__lte=today)).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)).exists()
    if pilotage:
        global_types.update(('PILOTAGE', 'ASSEMBLEE'))
    codes.update(global_types)
    from apps.governance.temporary_sc import operational_ctms
    ctms = operational_ctms(ctms)
    groups = groups.filter(ctm__in=operational_ctms(CTM.objects.all()))
    return {'ctms': ctms, 'groups': groups, 'types': codes, 'global_types': global_types}


def can_plan_reunion(scope, kind, ctm_id=None, wg_id=None):
    from apps.governance.temporary_sc import operational_ctms
    if wg_id:
        ctm_id = WG.objects.filter(pk=wg_id).values_list('ctm_id', flat=True).first()
    if ctm_id and not operational_ctms(CTM.objects.filter(pk=ctm_id)).exists():
        return False
    if kind not in scope['types']:
        return False
    if kind in scope['global_types']:
        return True
    if kind == 'CTM':
        return bool(ctm_id and scope['ctms'].filter(pk=ctm_id).exists())
    if kind == 'WG':
        return bool(wg_id and scope['groups'].filter(pk=wg_id).exists())
    return False
