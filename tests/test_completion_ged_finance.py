"""Régressions des périmètres GED et du registre financier raccordé."""
from types import SimpleNamespace

import pytest
from django.utils import timezone

from apps.governance import st_ged
from apps.governance.models import CTCProcessus, MandatOrganisation, PosteOrganisation
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from apps.governance.st_ged_models import STGEDIndexation
from apps.norms.models import NormeVersion
from tests.test_st_ged import ged as ged, prepared


@pytest.mark.django_db
def test_ged_code_search_requires_role_even_with_guessed_identifiers(ged, client, user_factory):
    g = ged
    values = prepared(g)
    client.force_login(user_factory(username='outside-ged'))
    assert client.get('/api/v1/st/ged/code-lookup/', {'code': 'GED-RECETTE-001'}).status_code == 403
    assert client.get(f'/api/v1/st/ged/{g.process.pk}/code-check/', {'code_id': values['code_id']}).status_code == 403


@pytest.mark.django_db
def test_ged_code_lookup_redacts_a_dossier_outside_work_queue(ged, client, norme_factory):
    g = ged
    other = CTCProcessus.objects.create(norme=norme_factory(), current_stage='MULTI_REVIEW')
    code = st_ged.approve_code(g.head, other.pk, 'GED-OUTSIDE', 'Autorisation fictive distincte', g.sc.pk)
    client.force_login(g.writer)
    response = client.get('/api/v1/st/ged/code-lookup/', {'code': code.code})
    assert response.status_code == 200
    data = response.json()
    assert data['used'] and data['restricted'] and not data['available']
    assert data['author'] == data['source_reference'] == data['sc'] == ''
    assert 'norme_id' not in data
    assert other.norme.reference_number not in response.content.decode()
    assert client.get(f'/api/v1/st/ged/{other.pk}/code-check/', {'code_id': code.pk}).status_code == 404
    client.force_login(g.head)
    assert client.get('/api/v1/st/ged/code-lookup/', {'code': code.code}).json()['norme_id'] == other.norme_id


@pytest.mark.django_db
def test_ged_legitimate_versions_do_not_count_as_duplicate_dossiers(ged, client):
    g = ged
    values = prepared(g)
    base = 0
    for _ in range(3):
        entry = st_ged.index(g.writer, g.process.pk, **{**values, 'base_version_id': base})
        base = entry.version_id
    client.force_login(g.writer)
    conformity = client.get('/api/v1/st/ged/').json()['statistics']['conformity']
    assert conformity['total'] == 3
    assert conformity['reference_unique'] is True
    assert conformity['duplicate_codes'] == 0


@pytest.mark.django_db
def test_ged_duplicate_detection_keeps_a_real_cross_dossier_conflict(ged, client, norme_factory):
    g = ged
    entry = st_ged.index(g.writer, g.process.pk, **prepared(g))
    other = CTCProcessus.objects.create(norme=norme_factory())
    version = NormeVersion.objects.create(norme=other.norme, version_number=1,
        title='Import historique incohérent', content='Contenu fictif', version_author=g.writer)
    # Simulate an existing malformed import. Normal service writes reject this
    # code/dossier mismatch; the indicator must still reveal legacy conflicts.
    STGEDIndexation.objects.create(process=other, version=version, code=entry.code,
        sc=entry.sc, group=entry.group, source=entry.source, report=entry.report,
        author=g.writer)
    client.force_login(g.writer)
    conformity = client.get('/api/v1/st/ged/').json()['statistics']['conformity']
    assert conformity['duplicate_codes'] == 1
    assert conformity['reference_unique'] is False


@pytest.fixture
def finance_actors(expert_factory, user_factory):
    version = prepare_matrix()
    version.status = 'VALIDATED'
    version.save()
    STAccessPolicy.objects.update_or_create(pk=1, defaults={'version': version, 'enabled': True})

    def member(number):
        expert = expert_factory(user=user_factory(username=f'finance-{number}'))
        post = PosteOrganisation.objects.get(code=f'ST-V3-{number:02}')
        MandatOrganisation.objects.create(expert=expert, poste=post, function=post.title,
            status='ACTIVE', start_date=timezone.localdate(), appointment_reference='Recette financière fictive')
        return expert.user
    return SimpleNamespace(writer=member(15), head=member(13), outsider=member(9))


def finance_data(**extra):
    return {'kind': 'FINANCE', 'reference': 'FICTIF-001', 'title': 'Dépense de recette',
        'content': 'Pièce de recette sans valeur officielle', 'source_reference': 'JUSTIFICATIF-FICTIF-001',
        'amount': '125.50', 'currency': 'USD', 'movement': 'DEPENSE',
        'operation_date': timezone.localdate().isoformat(), **extra}


@pytest.mark.django_db
def test_finance_creation_independent_confirmation_and_revision(finance_actors, client):
    g = finance_actors
    client.force_login(g.writer)
    response = client.post('/api/v1/st/records/', finance_data(), content_type='application/json')
    assert response.status_code == 201
    row = response.json()
    assert row['revision'] == 1 and row['versions'][0]['amount'] == '125.50'
    assert client.get('/api/v1/st/records/finance-summary/').json()['ledger'] == []
    url = f"/api/v1/st/records/{row['id']}/"
    decision = {'revision': 1, 'decision': 'CONFIRMED', 'comment': 'Justificatif contrôlé sur recette'}
    assert client.post(url + 'confirm/', decision, content_type='application/json').status_code == 403
    client.force_login(g.head)
    assert client.post(url + 'confirm/', decision, content_type='application/json').status_code == 200
    assert client.get('/api/v1/st/records/finance-summary/').json()['ledger'] == [
        {'currency': 'USD', 'movement': 'DEPENSE', 'amount': '125.50'}]
    client.force_login(g.writer)
    assert client.post(url + 'revise/', finance_data(revision=0), content_type='application/json').status_code == 409
    response = client.post(url + 'revise/', finance_data(revision=1, amount='150.00'), content_type='application/json')
    assert response.status_code == 200
    assert [v['amount'] for v in response.json()['versions']] == ['150.00', '125.50']
    assert client.get('/api/v1/st/records/finance-summary/').json()['ledger'][0]['amount'] == '125.50'


@pytest.mark.django_db
def test_finance_missing_data_and_other_pole_do_not_write(finance_actors, client):
    g = finance_actors
    client.force_login(g.writer)
    assert client.post('/api/v1/st/records/', finance_data(amount='0'), content_type='application/json').status_code == 400
    assert client.post('/api/v1/st/records/', finance_data(source_reference=''), content_type='application/json').status_code == 400
    client.force_login(g.outsider)
    assert client.post('/api/v1/st/records/', finance_data(), content_type='application/json').status_code == 403
    assert client.get('/api/v1/st/records/finance-summary/').status_code == 403
