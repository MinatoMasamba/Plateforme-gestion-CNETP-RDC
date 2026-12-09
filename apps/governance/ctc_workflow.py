"""Transitions historiques CTC, communes au web et à l'API.

Aucune action Phoenix n'est exécutée par ce module. Les habilitations sont
résolues au moment de l'acte ; les notifications suivent le commit.
"""
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from apps.core.models import AuditLog
from apps.experts.models import Expert
from apps.norms.models import Norme
from apps.validation.models import (
    EconomicReview, EcologicalReview, IndustrialConsultation,
    ISOReview, LegisticReview, ScheduleReview,
)
from .models import CTCMembership, CTCProcessus, PilotageMembreship, PlatformFreeze
from .phoenix_models import JournalMigration, MandatOrganisation
from .phoenix_runtime import active_st_mandate


class CTCWorkflowConflict(ValidationError):
    status_code = 409


class CTCWorkflowLocked(PermissionDenied):
    status_code = 423


def _writable(process):
    if PlatformFreeze.get_solo().is_locked:
        raise CTCWorkflowLocked('Plateforme verrouillée : action suspendue.')
    if process.norme.circuit_version != 'LEGACY':
        raise ValidationError('Utiliser le circuit Phoenix pour ce dossier.')


def coordinator_context(expert):
    # Import local : la résolution actuelle reste partagée avec les espaces CTC.
    from web.ctc_views import get_ctc_context
    if not expert or expert.status != 'ACTIVE' or not expert.user.is_active:
        raise PermissionDenied('Un compte et un expert actifs sont requis.')
    mandate = active_st_mandate(expert)
    if mandate and mandate.poste.status not in ('VALIDATED', 'ACTIVE'):
        raise PermissionDenied('Un poste confirmé est requis.')
    context = get_ctc_context(expert)
    if not context or context.get('ctc_sub_role') not in (
        'coordonnateur_principal', 'coordonnateur_adjoint',
    ):
        raise PermissionDenied('Action réservée aux coordonnateurs habilités.')
    return context


def record_action(expert, process, action, reason='', **details):
    mandate = active_st_mandate(expert)
    changes = {'scope': 'ctc', 'action': action, 'comment': reason, **details}
    if mandate:
        changes.update(mandate_id=mandate.pk, post_code=mandate.poste.code)
    AuditLog.objects.create(user=expert.user, action='UPDATE',
        content_type='CTCProcessus', object_id=process.pk,
        object_repr=process.norme.reference_number, changes=changes)
    if mandate:
        JournalMigration.objects.create(version=mandate.poste.organe.version,
            actor=expert.user, actor_name=expert.user.get_full_name(), mandate=mandate,
            actor_role=mandate.poste.st_sub_role, channel='CTC',
            operation=f'CTC_{action.upper()}', target=str(process.pk),
            after={'norme_id': process.norme_id, **details}, reason=reason)


def _notify_after_commit(user, title, body, **data):
    from apps.mobileapp.signals import create_notification_for_user
    transaction.on_commit(lambda: create_notification_for_user(
        user, title, body, 'SYSTEM', priority='HIGH', data=data,
    ))


def initialize_reviews(norme):
    """Crée les examens sans confondre affectataire et simple appartenance."""
    if norme.circuit_version != 'LEGACY':
        raise ValidationError('Utiliser les examens du circuit Phoenix.')
    from web.ctc_views import _effective_ctc_sub_role
    simulation = norme.source_reference == 'SIMULATION — SANS VALEUR OFFICIELLE'

    def eligible(sub_role, membership_role):
        people = {}
        for member in CTCMembership.objects.filter(role=membership_role,
                expert__status='ACTIVE', expert__user__is_active=True).select_related('expert__user', 'expert__structure'):
            expert = member.expert
            if expert.user.username.endswith('@example.invalid') != simulation:
                continue
            acronym = (expert.structure.acronym or '').upper() if expert.structure else ''
            if _effective_ctc_sub_role(expert, member.role, acronym) == sub_role:
                people[expert.pk] = expert
        ids = MandatOrganisation.objects.filter(status='ACTIVE',
            poste__st_sub_role=sub_role).values_list('expert_id', flat=True)
        for expert in Expert.objects.filter(pk__in=ids, status='ACTIVE', user__is_active=True).select_related('user', 'structure'):
            if expert.user.username.endswith('@example.invalid') != simulation:
                continue
            mandate = active_st_mandate(expert)
            if mandate and mandate.poste.st_sub_role == sub_role and mandate.poste.status in ('VALIDATED', 'ACTIVE'):
                people[expert.pk] = expert
        return people[min(people)] if people else None

    definitions = [
        (LegisticReview, 'legist', 'expert_juridique', 'LEGAL', 'Examen légistique CTC'),
        (ISOReview, 'expert', 'veille_acgt', 'ISO_EXPERT', 'Examen ISO / SADC'),
        (EcologicalReview, 'expert', 'sauvegardes_ci', 'ENVIRONMENTAL', 'Examen environnemental'),
        (EconomicReview, 'expert', 'economiste_foner', 'ECONOMIST', 'Évaluation économique'),
        (IndustrialConsultation, 'expert', 'liaison_fec', 'INDUSTRIAL', 'Consultation industrielle FEC'),
    ]
    results = []
    for model, field, role, membership_role, label in definitions:
        expert = eligible(role, membership_role)
        review, created = model.objects.get_or_create(norme=norme,
            defaults={'status': 'PENDING', field: expert})
        assigned = False
        if expert and not getattr(review, f'{field}_id'):
            setattr(review, field, expert)
            review.save(update_fields=[field, 'updated_at'])
            assigned = True
        # Une ancienne attribution ne peut pas être réécrite silencieusement.
        if expert and (created or assigned):
            _notify_after_commit(expert.user, f'{label} attribué',
                f'Le dossier {norme.reference_number} vous a été attribué.',
                norme_id=norme.pk, review_id=review.pk, review_type=model.__name__)
        results.append(review)
    planner = eligible('planification_recons', 'PLANNER')
    scientist = eligible('scientifique_inbtp', 'SCIENTIFIC')
    schedule, created = ScheduleReview.objects.get_or_create(norme=norme,
        defaults={'planner': planner, 'scientist': scientist})
    for field, expert in [('planner', planner), ('scientist', scientist)]:
        assigned = False
        if expert and not getattr(schedule, f'{field}_id'):
            setattr(schedule, field, expert)
            schedule.save(update_fields=[field, 'updated_at'])
            assigned = True
        if expert and (created or assigned):
            _notify_after_commit(expert.user, 'Examen méthodologique attribué',
                f'Le dossier {norme.reference_number} attend votre avis.',
                norme_id=norme.pk, review_id=schedule.pk, review_type='schedule')
    return results + [schedule]


@transaction.atomic
def validate_intake(processus, expert):
    context = coordinator_context(expert)
    process = CTCProcessus.objects.select_for_update().select_related('norme').get(pk=processus.pk)
    _writable(process)
    if process.returned_to_sc_at:
        raise CTCWorkflowConflict('Dossier renvoyé à la SC : une reprise explicite est requise.')
    if process.current_stage != 'RECEPTION' or process.intake_validated_at:
        raise CTCWorkflowConflict('Introduction déjà effectuée ou dossier hors réception.')
    if not all((process.received_at, process.indexed_at, process.sc_report_received_at)):
        raise ValidationError('Réception, rapport de SC et indexation requis avant introduction.')
    if context.get('st_matrix_v3'):
        from .st_ged import confirmed_for_intake, report_for
        if not report_for(process) or not confirmed_for_intake(process):
            raise ValidationError('Pièce du rapport de SC et confirmation documentaire du pôle 2 requises.')
    process.mark_intake_validated(expert)
    initialize_reviews(process.norme)
    record_action(expert, process, 'validate_intake', current_stage=process.current_stage)
    return process


@transaction.atomic
def transmit_to_pilotage(processus, expert):
    coordinator_context(expert)
    process = CTCProcessus.objects.select_for_update().select_related('norme').get(pk=processus.pk)
    _writable(process)
    if process.returned_to_sc_at:
        raise CTCWorkflowConflict('Dossier renvoyé à la SC : transmission interdite avant reprise.')
    if process.current_stage != 'INDUSTRIAL' or process.signed_out_at:
        raise ValidationError('Seul un dossier à l’étape industrielle non encore transmis peut être envoyé.')
    # Relire les avis : un jalon mémorisé n'est pas une preuve de leur état actuel.
    if not process.reviews_are_approved():
        raise ValidationError('Tous les examens CTC actuels doivent être acceptés.')
    fec = IndustrialConsultation.objects.select_for_update().filter(norme=process.norme).first()
    if not fec or fec.status != 'APPROVED' or not process.industrial_completed_at:
        raise ValidationError('La consultation industrielle FEC actuelle doit être acceptée.')
    if not process.consolidation_completed_at:
        raise ValidationError('La consolidation des examens doit être enregistrée avant la transmission.')
    if not process.validated_at or not process.validated_by_id:
        raise ValidationError('La validation finale du coordinateur est requise avant la transmission.')
    norme = Norme.objects.select_for_update().get(pk=process.norme_id)
    if not norme.can_transition_to('PILOTAGE_REVIEW'):
        raise CTCWorkflowConflict('Le statut de la norme ne permet pas sa transmission au Pilotage.')
    process.norme = norme
    process.mark_signed_out(expert)
    record_action(expert, process, 'transmit_pilotage', current_stage=process.current_stage)
    for member in PilotageMembreship.objects.filter(
            role__in=('PRESIDENT', 'RAPPORTEUR')).select_related('expert__user'):
        _notify_after_commit(member.expert.user, 'Dossier transmis au Pilotage',
            f'{norme.reference_number} a été transmis par la CTC.',
            norme_id=norme.pk, processus_id=process.pk, stage='SIGNED_OUT')
    return process


def ensure_review_phase(norme, expected='MULTI_REVIEW'):
    """À appeler dans la transaction de décision, avant toute écriture d'avis."""
    process = CTCProcessus.objects.select_for_update().select_related('norme').filter(norme=norme).first()
    if not process:
        raise ValidationError('Le processus CTC doit être initialisé.')
    _writable(process)
    if process.returned_to_sc_at:
        raise CTCWorkflowConflict('Dossier renvoyé : décision suspendue avant reprise explicite.')
    if process.current_stage != expected:
        raise ValidationError('Le dossier n’est pas dans la phase autorisée pour cet examen.')
    return process
