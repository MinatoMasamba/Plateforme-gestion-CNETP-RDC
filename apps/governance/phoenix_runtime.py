"""Résolution dynamique de la version d'organisation à afficher ou utiliser."""

from django.db.models import Q
from django.utils import timezone

from .phoenix_models import MandatOrganisation, Organe, OrganisationVersion, PosteOrganisation

ST_ORGANE_TYPES = (Organe.Type.ST, Organe.Type.ST_POLE)


def current_organisation_version():
    """Retourne l'édition institutionnelle courante.

    Une version simplement proposée ou créée ne remplace jamais
    silencieusement une autre édition déjà sélectionnée pour la préparation.
    """
    active = (
        OrganisationVersion.objects.filter(
            status=OrganisationVersion.Status.ACTIVE,
        ).order_by('-created_at', '-id').first()
    )
    if active:
        return active
    return (
        OrganisationVersion.objects.filter(
            status__in=[
                OrganisationVersion.Status.PROPOSED,
                OrganisationVersion.Status.VALIDATED,
            ],
        ).order_by('created_at', 'id').first()
    )


def current_st_version():
    """Le ST peut basculer sans activer ni remplacer toute l’organisation Phoenix."""
    from .st_operations_models import STAccessPolicy
    policy = STAccessPolicy.objects.select_related('version').filter(pk=1, enabled=True).first()
    return policy.version if policy else current_organisation_version()


def st_posts(version=None):
    """Postes de la Coordination du Secrétariat technique de la version sélectionnée."""
    version = version or current_st_version()
    if not version:
        return PosteOrganisation.objects.none()
    return (
        PosteOrganisation.objects.filter(
            organe__version=version, organe__type__in=ST_ORGANE_TYPES,
        )
        .select_related('organe')
        .order_by('organe__code', 'code')
    )


def active_st_mandate(expert, version=None):
    """Mandat en cours d'un expert sur un poste de la Coordination du ST."""
    version = version or current_st_version()
    if not version:
        return None
    today = timezone.localdate()
    return (
        MandatOrganisation.objects.filter(
            expert=expert,
            poste__organe__version=version,
            poste__organe__type__in=ST_ORGANE_TYPES,
            capacity='ORGANISATION',
            status='ACTIVE',
        )
        .filter(Q(start_date__isnull=True) | Q(start_date__lte=today))
        .filter(Q(end_date__isnull=True) | Q(end_date__gte=today))
        .select_related('poste__organe')
        .order_by('-start_date', '-pk')
        .first()
    )
