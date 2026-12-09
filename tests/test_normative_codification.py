import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone

from apps.experts.models import Expert
from apps.governance.models import MandatOrganisation, PosteOrganisation
from apps.governance.st_matrix import prepare_matrix
from apps.norms.codification import (
    confirm_official,
    duplicate_control,
    register_dossier,
)
from apps.norms.models import NormativeCodingRule, Norme, NormeCodingEvent


def phoenix_norm(title, reference):
    return Norme.all_objects.create(
        title=title,
        reference_number=reference,
        description='Dossier de recette',
        circuit_version='PHOENIX',
    )


@pytest.mark.django_db
def test_missing_rule_keeps_dossier_blocked_with_immutable_original_link(user_factory):
    actor = user_factory(username='coding-blocked')
    original = phoenix_norm('Original', 'DOS-ORIGINAL')
    derivative = phoenix_norm('Dossier dérivé', 'DOS-DERIVE')

    coding = register_dossier(
        norme=derivative,
        actor=actor,
        original_norme=original,
        requested_code=derivative.reference_number,
        source_reference='Décision non encore disponible',
    )

    coding.refresh_from_db()
    event = coding.events.get()
    assert coding.state == 'BLOCKED'
    assert coding.original_norme == original
    assert 'aucune nomenclature active validée' in coding.block_reason
    assert derivative.reference_number == 'DOS-DERIVE'
    with pytest.raises(ValidationError, match='immuable'):
        event.delete()


@pytest.fixture
def coding_rule():
    return NormativeCodingRule.objects.create(
        name='Règle de recette configurable',
        status='VALIDATED',
        enabled=True,
        provisional_pattern='TEST-PROV-{year}-{sequence:04d}',
        official_pattern='TEST-NCD-{year}-{sequence:04d}',
        validation_reference='Décision test de nomenclature validée',
        authority_reference='Acte test désignant l’autorité',
        authority_post_codes=['ST-V3-10'],
    )


def ctc_head(user_factory, expert_factory):
    version = prepare_matrix()
    version.status = 'VALIDATED'
    version.save()
    user = user_factory(username='coding-head')
    expert = expert_factory(user=user)
    poste = PosteOrganisation.objects.get(code='ST-V3-10')
    MandatOrganisation.objects.create(
        expert=expert,
        poste=poste,
        function=poste.title,
        status='ACTIVE',
        start_date=timezone.localdate(),
        appointment_reference='Mandat de recette',
    )
    return user


@pytest.mark.django_db
def test_validated_rule_reserves_and_officially_confirms_concurrently_safe_sequence(
    coding_rule, user_factory, expert_factory,
):
    actor = ctc_head(user_factory, expert_factory)
    norme = phoenix_norm('Projet codifié', 'SAISIE-LIBRE')

    coding = register_dossier(
        norme=norme,
        actor=actor,
        sc_code='SC-RECETTE',
        gt_code='GT-RECETTE',
        requested_code=norme.reference_number,
    )
    assert coding.state == 'PROVISIONAL'
    assert coding.provisional_code.startswith('TEST-PROV-')

    confirmed = confirm_official(
        norme=norme,
        actor=actor,
        authority_reference='Confirmation CTC de recette',
        source_reference='Dossier de décision de recette',
        offered_code=f'TEST-NCD-{timezone.localdate().year}-0001',
        sc_code='SC-RECETTE',
        gt_code='GT-RECETTE',
    )
    norme.refresh_from_db()
    assert confirmed.state == 'OFFICIAL'
    assert norme.reference_number == confirmed.official_code
    assert [event.action for event in confirmed.events.all()] == [
        'provisional_reserved',
        'official_confirmed',
    ]
    assert duplicate_control(confirmed.official_code).pk == confirmed.pk


@pytest.mark.django_db
def test_official_confirmation_requires_configured_ctc_authority(
    coding_rule, user_factory,
):
    norme = phoenix_norm('Projet non autorisé', 'SAISIE-LIBRE-2')
    register_dossier(norme=norme, actor=None, requested_code=norme.reference_number)

    with pytest.raises(PermissionDenied, match='habilité'):
        confirm_official(
            norme=norme,
            actor=user_factory(username='unmandated-coding'),
            authority_reference='Confirmation sans mandat',
            source_reference='Dossier sans mandat',
            sc_code='SC-X',
            gt_code='GT-X',
        )
    assert NormeCodingEvent.objects.filter(
        coding__norme=norme, action='official_confirmed',
    ).count() == 0


@pytest.mark.django_db
def test_normalized_duplicate_is_blocked_even_when_reference_case_differs(
    user_factory,
):
    actor = user_factory(username='coding-duplicate')
    first = phoenix_norm('Premier dossier', 'DOS-CONTROLE')
    second = phoenix_norm('Deuxième dossier', 'dos-controle')
    register_dossier(norme=first, actor=actor, requested_code=first.reference_number)

    with pytest.raises(ValidationError, match='déjà'):
        register_dossier(norme=second, actor=actor, requested_code=second.reference_number)
    assert NormeCodingEvent.objects.filter(coding__norme=first).count() == 1
