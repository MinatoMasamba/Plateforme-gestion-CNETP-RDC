"""Présentation des examens attribués, sans accorder de permission d'écriture."""
from django.urls import reverse
from apps.validation.models import (ISOReview, LegisticReview, EcologicalReview,
    EconomicReview, ScheduleReview, IndustrialConsultation)
from .models import PlatformFreeze


def panel_for(expert, norme, process, context):
    if norme.circuit_version != 'LEGACY' or not process:
        return None
    role = context.get('ctc_sub_role')
    definitions = {
        'veille_acgt': (ISOReview, 'expert', 'iso', 'ISO / SADC', 'harmonization_notes'),
        'expert_juridique': (LegisticReview, 'legist', 'legal', 'Légistique', 'comments'),
        'sauvegardes_ci': (EcologicalReview, 'expert', 'ecologique', 'Sauvegardes environnementales', 'comments'),
        'economiste_foner': (EconomicReview, 'expert', 'economique', 'Évaluation économique', 'comments'),
        'planification_recons': (ScheduleReview, 'planner', 'planner', 'Planification et chronogramme', 'planner_notes'),
        'scientifique_inbtp': (ScheduleReview, 'scientist', 'scientist', 'Avis scientifique', 'scientist_notes'),
        'liaison_fec': (IndustrialConsultation, 'expert', 'industrial', 'Consultation industrielle FEC', 'fec_feedback'),
    }
    if role not in definitions:
        return None
    model, owner, kind, title, note = definitions[role]
    review = model.objects.filter(norme=norme, **{owner: expert}).first()
    if not review:
        return None
    field = f'{owner}_status' if model is ScheduleReview else 'status'
    expected = 'INDUSTRIAL' if kind == 'industrial' else 'MULTI_REVIEW'
    can_decide = process.current_stage == expected and not process.returned_to_sc_at
    reason = '' if can_decide else 'Décision indisponible dans la phase actuelle du dossier.'
    if kind == 'legal' and review.status not in ('PENDING', 'ASSIGNED', 'IN_REVIEW'):
        can_decide = False
        reason = 'Cet examen légistique est décidé. Une reprise doit être explicitement autorisée.'
    if PlatformFreeze.get_solo().is_locked:
        can_decide = False
        reason = 'La plateforme est verrouillée : votre avis reste consultable.'
    if kind == 'legal':
        url = f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/'
        reject_url = f'/api/v1/legistic-reviews/{review.pk}/reject_review/'
    elif model is ScheduleReview:
        url = reverse('web:ctc_methodology_action', args=[review.pk]); reject_url = url
    elif kind == 'industrial':
        url = reverse('web:ctc_industrial_action', args=[review.pk]); reject_url = url
    else:
        url = reverse('web:ctc_review_action', args=[kind, review.pk]); reject_url = url
    result = {'kind': kind, 'title': title, 'status': getattr(review, field),
        'status_label': getattr(review, f'get_{field}_display')(), 'notes': getattr(review, note) or '',
        'can_decide': can_decide, 'reason': reason, 'url': url, 'reject_url': reject_url,
        'date': review.review_end_date, 'iso_references': getattr(review, 'iso_references', '')}
    return result
