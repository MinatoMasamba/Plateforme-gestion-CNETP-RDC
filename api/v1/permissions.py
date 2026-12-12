from rest_framework import permissions


def is_ctc_coordinator(user):
    """Resolve CTC coordination from the current mandate when Phoenix is enabled."""
    if not (user and user.is_authenticated and user.is_active):
        return False
    from apps.governance.st_operations_models import STAccessPolicy
    if STAccessPolicy.objects.filter(enabled=True).exists():
        expert = getattr(user, 'expert_profile', None)
        if expert is None or expert.status != 'ACTIVE':
            return False
        from apps.governance.phoenix_runtime import active_st_mandate
        mandate = active_st_mandate(expert)
        return bool(
            mandate
            and mandate.poste.st_sub_role
            in ('coordonnateur_principal', 'coordonnateur_adjoint')
        )
    return bool(getattr(user, 'is_ctc_staff', False))


class IsExpert(permissions.BasePermission):
    """Permission : Utilisateur est un expert inscrit"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_expert
        )
    
    def has_object_permission(self, request, view, obj):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_expert
        )


class IsCTCCoordinator(permissions.BasePermission):
    """Le titre de coordination vient du mandat courant après la bascule ST."""
    def has_permission(self, request, view):
        return is_ctc_coordinator(request.user)


class IsPilotageMembershipManager(permissions.BasePermission):
    """Habilitation explicite pour créer ou modifier un rôle institutionnel."""

    action_permissions = {
        'create': 'governance.add_pilotagemembreship',
        'update': 'governance.change_pilotagemembreship',
        'partial_update': 'governance.change_pilotagemembreship',
        'destroy': 'governance.delete_pilotagemembreship',
    }

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        if user.is_superuser:
            return True
        action_permission = self.action_permissions.get(getattr(view, 'action', None))
        if action_permission and user.has_perm(action_permission):
            return True
        from apps.governance.organisation_permissions import is_organisation_president
        return bool(is_organisation_president(user))


class IsSTFinance(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        from apps.governance.st_operations_models import STAccessPolicy
        if not STAccessPolicy.objects.filter(enabled=True).exists():
            return IsCTCCoordinator().has_permission(request, view)
        from apps.governance.st_operations import actor_mandate
        from django.core.exceptions import PermissionDenied
        try:
            mandate = actor_mandate(request.user)
            if mandate.poste.organe.code != 'ST-P3':
                return False
            if getattr(view, 'action', None) in ('confirm', 'reject', 'mark_as_paid', 'resolve_contestation', 'update', 'partial_update', 'destroy'):
                return mandate.poste.category == 'POLE_HEAD'
            return True
        except PermissionDenied:
            return False


class IsMinister(permissions.BasePermission):
    """Permission : Utilisateur est ministre"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_minister
        )


class IsExpertOrCTC(permissions.BasePermission):
    """Permission : Expert OU Coordinateur CTC"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            (request.user.is_expert or is_ctc_coordinator(request.user))
        )


class IsOwnerOrCTC(permissions.BasePermission):
    """Permission : Propriétaire de l'objet OU Coordinateur CTC"""
    
    def has_object_permission(self, request, view, obj):
        # Les coordinateurs CTC / staff peuvent tout modifier
        if (
            getattr(request.user, 'is_superuser', False)
            or getattr(request.user, 'is_staff', False)
            or is_ctc_coordinator(request.user)
        ):
            return True

        # L'utilisateur ne peut modifier ses propres données
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        if hasattr(obj, 'created_by') and obj.created_by == request.user:
            return True
        
        return False


class IsMeetingOrganizerOrCTC(permissions.BasePermission):
    """Permission : Organisateur de la réunion (gestion de l'émargement) OU Coordinateur CTC/Admin."""

    def has_object_permission(self, request, view, obj):
        if is_ctc_coordinator(request.user) or request.user.is_superuser:
            return True
        expert = getattr(request.user, 'expert_profile', None)
        if not expert:
            return False
        return obj.reunion.organisateur_id == expert.id


def user_ctm_scope(user):
    """Périmètre CTM/SC (sous-commissions) visible par l'utilisateur.

    Retourne ``None`` uniquement pour une habilitation transverse explicite.
    Les autres utilisateurs authentifiés sans expertise validée restent sans
    périmètre, plutôt que d'hériter d'un accès global.
    """
    if not (user and user.is_authenticated):
        return set()
    if (
        getattr(user, 'is_superuser', False)
        or getattr(user, 'is_staff', False)
        or is_ctc_coordinator(user)
    ):
        return None
    expert = getattr(user, 'expert_profile', None)
    if expert is None or expert.status != 'ACTIVE':
        return set()
    # La direction / le pilotage garde une vue transverse.
    try:
        from apps.governance.models import PilotageMembreship
        if PilotageMembreship.objects.filter(
            expert=expert, expert__status='ACTIVE',
        ).exists():
            return None
    except Exception:
        pass
    from apps.norms.editorial import current_assignments
    scope = set(current_assignments(expert).values_list('ctm_id', flat=True))
    scope.discard(None)
    from apps.governance.models import CTM, WG
    from django.db.models import Q
    from apps.governance.temporary_sc import operational_ctms
    scope.update(CTM.objects.filter(Q(scientific_president=expert) | Q(secretary=expert) | Q(rapporteur=expert)).values_list('pk', flat=True))
    scope.update(WG.objects.filter(Q(president=expert) | Q(secretary=expert) | Q(rapporteur=expert)).values_list('ctm_id', flat=True))
    return set(operational_ctms(CTM.objects.filter(pk__in=scope)).values_list('pk', flat=True))


def has_active_assignment(expert, ctm_id, wg_id=None):
    """Confirmer qu'un expert actif possède une affectation officielle."""
    if expert is None or expert.status != 'ACTIVE' or not ctm_id:
        return False
    from apps.norms.editorial import current_assignments
    from apps.governance.models import CTM
    from apps.governance.temporary_sc import operational_ctms
    if not operational_ctms(CTM.objects.filter(pk=ctm_id)).exists():
        return False
    assignments = current_assignments(expert).filter(ctm_id=ctm_id)
    if wg_id:
        assignments = assignments.filter(wg_id=wg_id)
    return assignments.exists()


def is_active_meeting_participant(expert, reunion):
    """Require a live invitation and an active expert account."""
    if expert is None or expert.status != 'ACTIVE' or reunion is None:
        return False
    from apps.governance.temporary_sc import operational
    if not operational(reunion.ctm or (reunion.wg.ctm if reunion.wg_id else None)):
        return False
    from apps.meetings.models import ReunionParticipant

    if not ReunionParticipant.objects.filter(reunion=reunion, expert=expert).exists():
        return False
    return True


class IsExpertOfCTM(permissions.BasePermission):
    """Permission : l'objet doit appartenir au CTM/SC de l'expert.

    Les coordinateurs CTC, le staff et les superusers ne sont pas restreints.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if (
            getattr(request.user, 'is_superuser', False)
            or is_ctc_coordinator(request.user)
            or getattr(request.user, 'is_staff', False)
        ):
            return True
        scope = user_ctm_scope(request.user)
        if scope is None:
            return True
        target_ctm_id = getattr(obj, 'ctm_id', None)
        if target_ctm_id is None and hasattr(obj, 'ctm'):
            target_ctm_id = getattr(obj.ctm, 'id', None)
        if target_ctm_id is None:
            return True
        return target_ctm_id in scope


class ReadOnly(permissions.BasePermission):
    """Permission : Lecture seule"""
    
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS


class IsPublicOrAuthenticated(permissions.BasePermission):
    """Permission : Lecture publique (GET) OU utilisateur authentifié"""
    
    def has_permission(self, request, view):
        # GET, HEAD, OPTIONS sont autorisés sans auth
        if request.method in permissions.SAFE_METHODS:
            return True
        # Autres méthodes nécessitent l'authentification
        return request.user and request.user.is_authenticated


class IsLegist(permissions.BasePermission):
    """Permission : Utilisateur est un légiste enregistré"""
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        # Vérifier que l'utilisateur est un expert avec statut actif
        if hasattr(request.user, 'expert_profile'):
            expert = request.user.expert_profile
            return expert.status == 'ACTIVE'
        return False


class IsMemberOfAnySharedCTM(permissions.BasePermission):
    """Permission : Permet aux experts de communiquer s'ils appartiennent au même CTM."""

    def has_permission(self, request, view):
        # Seuls les utilisateurs authentifiés et experts peuvent initier ou voir des conversations de messagerie.
        if not (request.user and request.user.is_authenticated and hasattr(request.user, 'expert_profile')):
            return False
        return True

    def has_object_permission(self, request, view, obj):
        # Pour les messages existants, vérifier si l'utilisateur actuel est l'expéditeur ou le destinataire
        # et s'ils appartiennent au même CTM.
        if not (request.user and request.user.is_authenticated and hasattr(request.user, 'expert_profile')):
            return False

        current_ctm = request.user.expert_profile.ctm

        if obj.sender == request.user:
            # L'utilisateur est l'expéditeur, vérifier le destinataire
            if obj.recipient and hasattr(obj.recipient, 'expert_profile'):
                recipient_ctm = obj.recipient.expert_profile.ctm
                return current_ctm is not None and current_ctm == recipient_ctm
            # Si pas de destinataire, pas de restriction de CTM ici
            return True 

        elif obj.recipient == request.user:
            # L'utilisateur est le destinataire, vérifier l'expéditeur
            if obj.sender and hasattr(obj.sender, 'expert_profile'):
                sender_ctm = obj.sender.expert_profile.ctm
                return current_ctm is not None and current_ctm == sender_ctm
            return True
        
        return False # Par défaut, refuser l'accès si aucune des conditions n'est remplie.


def _get_expert(user):
    return getattr(user, 'expert_profile', None)


def _is_staff_like(user):
    return bool(
        user
        and user.is_authenticated
        and (
            getattr(user, 'is_superuser', False)
            or getattr(user, 'is_staff', False)
            or is_ctc_coordinator(user)
        )
    )


def _is_reunion_officer(expert, reunion):
    """Bureau désigné du CTM/WG de la réunion."""
    if expert is None or expert.status != 'ACTIVE' or reunion is None:
        return False
    if reunion.ctm_id and reunion.ctm is not None:
        if expert.pk in (reunion.ctm.scientific_president_id, reunion.ctm.secretary_id, reunion.ctm.rapporteur_id):
            return True
    if reunion.wg_id and reunion.wg is not None:
        if expert.pk in (reunion.wg.president_id, reunion.wg.secretary_id, reunion.wg.rapporteur_id):
            return True
    return False


def _is_reunion_officer_anywhere(expert):
    """Au moins un droit de convocation explicite, sans affectation obligatoire."""
    from apps.meetings.services.planning import planning_scope
    return bool(planning_scope(expert)['types'])


class IsReunionManager(permissions.BasePermission):
    """Créer/administrer une réunion dans le périmètre de son bureau ou mandat."""

    def has_permission(self, request, view):
        if _is_staff_like(request.user):
            return True
        if getattr(view, 'action', None) == 'create':
            return _is_reunion_officer_anywhere(_get_expert(request.user))
        # Pour les actions sur un objet, le contrôle fin se fait dans
        # ``has_object_permission`` (organisateur, secrétaire, rapporteur).
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if _is_staff_like(request.user):
            return True
        expert = _get_expert(request.user)
        reunion = getattr(obj, 'reunion', obj)
        if getattr(reunion, 'organisateur_id', None) and reunion.organisateur_id == getattr(expert, 'pk', None):
            return True
        from apps.meetings.services.planning import planning_scope, can_plan_reunion
        return can_plan_reunion(planning_scope(expert), reunion.type, reunion.ctm_id, reunion.wg_id)



class IsInvitedToReunion(permissions.BasePermission):
    """Seul un invité de la réunion peut rejoindre la salle."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        expert = _get_expert(request.user)
        reunion = getattr(obj, 'reunion', obj)
        return is_active_meeting_participant(expert, reunion)


class IsReunionParticipantOrManager(permissions.BasePermission):
    """Un invité voit le roster ; un gestionnaire peut le modifier."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if IsReunionManager().has_object_permission(request, view, obj):
            return True
        expert = _get_expert(request.user)
        reunion = getattr(obj, 'reunion', obj)
        return is_active_meeting_participant(expert, reunion)
