"""Service commun de codification normative CTC / Phoenix.

Le service ne contient aucune nomenclature institutionnelle. Une allocation
officielle n'est possible qu'avec une règle activée et validée en base.
"""
from string import Formatter

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.core.models import AuditLog
from .models import NormativeCodingRule, Norme, NormeCoding, NormeCodingEvent


ALLOWED_FIELDS = {'year', 'sequence', 'norme_id', 'sc_code', 'gt_code'}


def normalize_code(value):
    return ' '.join(str(value or '').split()).casefold()


def _pattern_fields(pattern):
    fields = set()
    try:
        for _, field, format_spec, conversion in Formatter().parse(pattern):
            if field:
                fields.add(field)
            if format_spec and '{' in format_spec:
                raise ValueError
            if conversion not in (None, 's'):
                raise ValueError
    except (KeyError, ValueError) as exc:
        raise ValidationError('Le format de codification est invalide.') from exc
    return fields


def validate_rule(rule):
    fields = set()
    for name in ('provisional_pattern', 'official_pattern'):
        pattern = (getattr(rule, name, '') or '').strip()
        if not pattern:
            raise ValidationError('Les formats provisoire et officiel sont obligatoires.')
        fields |= _pattern_fields(pattern)
    if fields - ALLOWED_FIELDS:
        raise ValidationError('Le format contient un paramètre non autorisé.')
    if rule.status == NormativeCodingRule.Status.VALIDATED:
        if not rule.validation_reference.strip() or not rule.authority_reference.strip():
            raise ValidationError('Une règle validée exige ses références institutionnelles.')
        if not isinstance(rule.authority_post_codes, list) or not all(
            isinstance(code, str) and code.strip() for code in rule.authority_post_codes
        ):
            raise ValidationError('Les postes autorisés à confirmer doivent être explicitement configurés.')
        if not rule.authority_post_codes:
            raise ValidationError('Au moins un poste confirmateur doit être configuré.')
    if rule.enabled and rule.status != NormativeCodingRule.Status.VALIDATED:
        raise ValidationError('Seule une règle validée peut être activée.')


def _audit(actor, norme, action, **changes):
    AuditLog.objects.create(
        user=actor,
        action='UPDATE',
        content_type='Norme',
        object_id=norme.pk,
        object_repr=norme.reference_number[:200],
        changes={'scope': 'normative', 'subsystem': 'codification', 'action': action, **changes},
    )


def _event(coding, action, *, actor=None, code='', source_reference='', authority_reference='', metadata=None):
    return NormeCodingEvent.objects.create(
        coding=coding,
        action=action,
        state=coding.state,
        code=code,
        rule=coding.rule,
        actor=actor,
        authority_reference=authority_reference,
        source_reference=source_reference,
        metadata=metadata or {},
    )


def _active_rule():
    return NormativeCodingRule.objects.select_for_update().filter(
        enabled=True,
        status=NormativeCodingRule.Status.VALIDATED,
    ).first()


def _claim_key(value, exclude_coding=None):
    key = normalize_code(value)
    query = NormeCoding.objects.filter(code_key=key)
    if exclude_coding:
        query = query.exclude(pk=exclude_coding.pk)
    if query.exists():
        raise ValidationError('Cette référence est déjà attribuée à un autre dossier.', code='duplicate_code')
    return key


def current_state(norme):
    try:
        return norme.coding
    except NormeCoding.DoesNotExist:
        return None


def payload(norme):
    coding = current_state(norme)
    if not coding:
        return {'state': 'UNREGISTERED', 'blocked': True, 'history': []}
    return {
        'state': coding.state,
        'blocked': coding.state == NormeCoding.State.BLOCKED,
        'block_reason': coding.block_reason,
        'provisional_code': coding.provisional_code,
        'official_code': coding.official_code,
        'authority_reference': coding.authority_reference,
        'original_dossier_id': (
            coding.original_norme.phoenix_dossier.pk
            if coding.original_norme_id and hasattr(coding.original_norme, 'phoenix_dossier')
            else None
        ),
        'history': list(coding.events.values(
            'id', 'action', 'state', 'code', 'authority_reference',
            'source_reference', 'created_at',
        )),
    }


@transaction.atomic
def register_dossier(*, norme, actor=None, original_norme=None, sc_code='', gt_code='',
                     requested_code=None, source_reference=''):
    """Initialise le dossier, en état BLOQUÉ si aucune règle n'est confirmée."""
    norme = Norme.all_objects.select_for_update().get(pk=norme.pk)
    if original_norme and original_norme.pk == norme.pk:
        raise ValidationError('Le dossier original doit être différent du dossier courant.')
    coding, created = NormeCoding.objects.get_or_create(
        norme=norme,
        defaults={'original_norme': original_norme},
    )
    if not created:
        return coding
    rule = _active_rule()
    if not rule:
        code = (requested_code or norme.reference_number).strip()
        coding.code_key = _claim_key(code, coding) if code else None
        coding.original_norme = original_norme
        coding.block_reason = (
            "Codification institutionnelle bloquée : aucune nomenclature active "
            "validée n'est configurée."
        )
        coding.save(update_fields=['original_norme', 'code_key', 'block_reason', 'updated_at'])
        _event(
            coding, 'blocked',
            actor=actor, code=code, source_reference=source_reference,
            metadata={'reason': coding.block_reason, 'sc_code': sc_code, 'gt_code': gt_code},
        )
        _audit(actor, norme, 'coding_blocked', coding_id=coding.pk, reason=coding.block_reason)
        return coding

    validate_rule(rule)
    if original_norme and original_norme.pk == norme.pk:
        raise ValidationError('Le dossier original doit être différent du dossier courant.')
    rule.last_sequence += 1
    rule.save(update_fields=['last_sequence', 'updated_at'])
    values = {
        'year': timezone.localdate().year,
        'sequence': rule.last_sequence,
        'norme_id': norme.pk,
        'sc_code': sc_code,
        'gt_code': gt_code,
    }
    code = rule.provisional_pattern.format_map(values).strip()
    if not code or len(code) > 120:
        raise ValidationError('Le format provisoire produit un code invalide.')
    coding.rule = rule
    coding.sequence = rule.last_sequence
    coding.provisional_code = code
    coding.code_key = _claim_key(code, coding)
    coding.state = NormeCoding.State.PROVISIONAL
    coding.original_norme = original_norme
    coding.save()
    try:
        norme.reference_number = code
        norme.save(update_fields=['reference_number', 'updated_at'])
    except IntegrityError as exc:
        raise ValidationError('Cette référence est déjà attribuée.', code='duplicate_code') from exc
    _event(
        coding, 'provisional_reserved', actor=actor, code=code,
        source_reference=source_reference,
        metadata={
            'sequence': coding.sequence,
            'sc_code': sc_code,
            'gt_code': gt_code,
        },
    )
    _audit(actor, norme, 'coding_provisional_reserved', coding_id=coding.pk, code=code)
    return coding


def record_ged_candidate(*, norme, actor, code, source_reference):
    """Ajoute le candidat documentaire sans lui conférer un statut officiel."""
    coding = current_state(norme)
    if not coding:
        coding = register_dossier(
            norme=norme, actor=actor, requested_code=norme.reference_number,
            source_reference=source_reference,
        )
    _event(
        coding, 'ctc_candidate', actor=actor, code=code.strip(),
        source_reference=source_reference,
    )
    return coding


def _actor_post_codes(user):
    from apps.governance.models import MandatOrganisation
    today = timezone.localdate()
    return set(MandatOrganisation.objects.filter(
        expert__user=user, status='ACTIVE', capacity='ORGANISATION',
    ).filter(Q(start_date__isnull=True) | Q(start_date__lte=today)).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=today)
    ).values_list('poste__code', flat=True))


@transaction.atomic
def confirm_official(*, norme, actor, authority_reference, source_reference='',
                     offered_code=None, sc_code='', gt_code=''):
    """Confirme atomiquement le code officiel selon la règle validée configurée."""
    norme = Norme.all_objects.select_for_update().get(pk=norme.pk)
    coding = NormeCoding.objects.select_for_update().select_related('rule').get(norme=norme)
    rule = _active_rule()
    if not rule:
        coding.state = NormeCoding.State.BLOCKED
        coding.block_reason = 'Confirmation officielle bloquée : règle validée active absente.'
        coding.save(update_fields=['state', 'block_reason', 'updated_at'])
        _event(
            coding, 'confirmation_blocked', actor=actor,
            authority_reference=authority_reference, source_reference=source_reference,
            metadata={'reason': coding.block_reason},
        )
        return coding
    if coding.state == NormeCoding.State.OFFICIAL:
        return coding
    if not authority_reference.strip() or not source_reference.strip():
        raise ValidationError('La confirmation exige sa référence d’autorité et la référence du dossier.')
    if coding.state == NormeCoding.State.BLOCKED:
        rule.last_sequence += 1
        rule.save(update_fields=['last_sequence', 'updated_at'])
        provisional_values = {
            'year': timezone.localdate().year,
            'sequence': rule.last_sequence,
            'norme_id': norme.pk,
            'sc_code': sc_code,
            'gt_code': gt_code,
        }
        provisional = rule.provisional_pattern.format_map(provisional_values).strip()
        coding.rule = rule
        coding.sequence = rule.last_sequence
        coding.provisional_code = provisional
        coding.code_key = _claim_key(provisional, coding)
        coding.state = NormeCoding.State.PROVISIONAL
        coding.block_reason = ''
        coding.save()
        _event(
            coding, 'provisional_reserved', actor=actor, code=provisional,
            source_reference=source_reference,
            metadata={'sequence': coding.sequence, 'sc_code': sc_code, 'gt_code': gt_code},
        )
    if coding.rule_id != rule.pk or coding.sequence is None or coding.state != NormeCoding.State.PROVISIONAL:
        raise ValidationError('Le dossier doit posséder une réservation provisoire de la règle active.')
    if not set(rule.authority_post_codes) & _actor_post_codes(actor):
        raise PermissionDenied('Le mandat institutionnel de confirmation n’est pas habilité.')
    values = {
        'year': timezone.localdate().year,
        'sequence': coding.sequence,
        'norme_id': norme.pk,
        'sc_code': '',
        'gt_code': '',
    }
    original_event = coding.events.filter(action='provisional_reserved').order_by('-pk').first()
    if original_event:
        values['sc_code'] = original_event.metadata.get('sc_code', '')
        values['gt_code'] = original_event.metadata.get('gt_code', '')
    code = rule.official_pattern.format_map(values).strip()
    if not code or len(code) > 120:
        raise ValidationError('Le format officiel produit un code invalide.')
    if offered_code and normalize_code(offered_code) != normalize_code(code):
        raise ValidationError('Le code proposé ne correspond pas à la nomenclature officielle validée.')
    code_key = _claim_key(code, coding)
    coding.state = NormeCoding.State.OFFICIAL
    coding.official_code = code
    coding.code_key = code_key
    coding.authority_reference = authority_reference.strip()
    coding.confirmed_by = actor
    coding.confirmed_at = timezone.now()
    coding.block_reason = ''
    coding.save()
    try:
        norme.reference_number = code
        norme.save(update_fields=['reference_number', 'updated_at'])
    except IntegrityError as exc:
        raise ValidationError('Ce code officiel est déjà attribué.', code='duplicate_code') from exc
    _event(
        coding, 'official_confirmed', actor=actor, code=code,
        authority_reference=coding.authority_reference, source_reference=source_reference,
        metadata={'sequence': coding.sequence},
    )
    _audit(
        actor, norme, 'coding_official_confirmed', coding_id=coding.pk,
        code=code, authority_reference=coding.authority_reference,
    )
    return coding


def duplicate_control(value):
    """Contrôle partagé, insensible à la casse, avant affectation."""
    key = normalize_code(value)
    allocations = list(
        NormeCoding.objects.filter(
            Q(code_key=key) | Q(provisional_code__iexact=value) | Q(official_code__iexact=value)
        ).select_related('norme', 'original_norme')[:1]
    )
    if not allocations:
        allocations = list(Norme.all_objects.filter(reference_number__iexact=value)[:1])
    return allocations[0] if allocations else None
