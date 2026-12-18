import pytest

from apps.experts.models import Expert, Structure
from django.urls import reverse
from django.utils import timezone

from apps.governance.models import (
    AffectationSousCommission, CTCMembership, MandatOrganisation, OrganisationVersion, Organe,
    PosteOrganisation, TechnicalCell,
)
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from web.ctc_experts import build_expert_directory, build_traceability

pytestmark = pytest.mark.django_db


@pytest.fixture
def ctc_member(user_factory, expert_factory):
    expert = expert_factory(
        user=user_factory(username='ctc-directory', email='ctc-directory@example.test'),
    )
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(), expert=expert, role='COORDINATOR')
    return expert


def test_directory_lists_experts_without_inventing_data(ctc_member, expert_factory, user_factory):
    other = expert_factory(user=user_factory(username='plain-expert', email='plain-expert@example.test'))
    directory = build_expert_directory(ctc_member)
    assert directory['total'] >= 2
    ids = {row['id'] for row in directory['rows']}
    assert ctc_member.pk in ids and other.pk in ids
    # Aucune affectation, complétude ni activité ne doit être inventée.
    plain = next(row for row in directory['rows'] if row['id'] == other.pk)
    assert plain['affectation'] == 'aucune'
    assert plain['editions'] == 0
    assert plain['minutes'] == 0


def test_directory_reports_completeness_from_real_fields(ctc_member, expert_factory, user_factory):
    expert = expert_factory(user=user_factory(username='incomplete', email='incomplete@example.test'))
    expert.specialties = ''
    expert.save(update_fields=['specialties'])
    directory = build_expert_directory(ctc_member)
    row = next(r for r in directory['rows'] if r['id'] == expert.pk)
    assert row['complete'] is False
    assert 'CV' in row['missing'] or 'domaine de compétence' in row['missing']


def test_directory_readonly_and_no_trace_invention(ctc_member):
    trace = build_traceability(ctc_member)
    assert isinstance(trace, list)


def test_ctc_expert_module_renders(client, ctc_member):
    client.force_login(ctc_member.user)
    response = client.get('/ctc/')
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Experts et affectations' in content
    assert 'Traçabilité' in content
    assert 'Mon rôle et mes droits' in content


def test_directory_and_detail_use_adopted_assignments_when_no_version_is_active(client, ctc_member, expert_factory):
    preliminary = OrganisationVersion.objects.create(
        code='preliminaire', name='Préparation', source_document='Préparation',
    )
    Organe.objects.create(
        version=preliminary, code='SC-GF', type='SC', name='Catalogue préliminaire', source_reference='Préparation',
    )
    adopted = OrganisationVersion.objects.create(
        code='reorganisation-2026-10-15', name='Réorganisation', source_document='Rapport adopté',
    )
    sc = Organe.objects.create(
        version=adopted, code='SC-GF', type='SC', name='Géotechnique et fondations', source_reference='Rapport adopté',
    )
    target = expert_factory()
    for key, primary in [('principal', True), ('contribution', False)]:
        AffectationSousCommission.objects.create(
            version=adopted, expert=target, sc=sc, source_key=key, source_kind='REPORT_PROPOSAL',
            status='MIGRATED', is_primary=primary, effective_from=timezone.localdate(),
            migration_reference='Annexe du rapport', batch_reference='recette', source_database_sha256='0' * 64,
            source_snapshot={'reference': 'Annexe du rapport'},
        )

    directory = build_expert_directory(ctc_member)
    assert directory['referential']['code'] == adopted.code
    assert directory['scs'][0]['experts'] == 1
    client.force_login(ctc_member.user)
    response = client.get(reverse('web:ctc_expert_detail', args=[target.pk]))
    assert response.status_code == 200
    assert 'data-assignment-code="SC-GF">Géotechnique et fondations' in response.content.decode()
    assert 'Aucune session' in response.content.decode()


def test_expert_detail_follows_directory_access_for_st_posts(client, expert_factory, user_factory):
    version = prepare_matrix()
    STAccessPolicy.objects.create(version=version, enabled=True)
    target = expert_factory()
    url = reverse('web:ctc_expert_detail', args=[target.pk])
    for code, expected_status in [('ST-V3-01', 200), ('ST-V3-11', 403)]:
        viewer = expert_factory(user=user_factory(username=f'directory-{code}', email=f'{code}@example.test'))
        post = PosteOrganisation.objects.get(code=code, organe__version=version)
        MandatOrganisation.objects.create(
            expert=viewer, poste=post, function=post.title, status='ACTIVE',
            appointment_reference='Mandat de recette', start_date=timezone.localdate(),
        )
        client.force_login(viewer.user)
        assert client.get(url).status_code == expected_status
