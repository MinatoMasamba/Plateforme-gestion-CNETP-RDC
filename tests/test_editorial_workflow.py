from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework.test import APIClient

from apps.governance.models import Affectation
from apps.norms.models import NormeVersion, NormeTechnicalNote, NormeTechnicalNoteRevision
from apps.mobileapp.models import Notification

pytestmark = pytest.mark.django_db


@pytest.fixture
def dossier(user_factory, expert_factory, ctm_factory, wg_factory, norme_factory):
    ctm = ctm_factory()
    secretary = expert_factory(user=user_factory(username='secretaire', is_expert=True))
    member = expert_factory(user=user_factory(username='membre', is_expert=True))
    rapporteur = expert_factory(user=user_factory(username='rapporteur', is_expert=True))
    wg = wg_factory(ctm=ctm, secretary=secretary, rapporteur=rapporteur)
    for expert in (secretary, member, rapporteur):
        Affectation.objects.create(expert=expert, ctm=ctm, wg=wg)
    norme = norme_factory(ctm=ctm, wg=wg)
    version = NormeVersion.objects.create(norme=norme, version_number=1, title='Initiale', content='Texte officiel', version_author=secretary.user)
    return SimpleNamespace(ctm=ctm, wg=wg, secretary=secretary, member=member, rapporteur=rapporteur, norme=norme, version=version)


def api(expert):
    client = APIClient()
    client.force_authenticate(expert.user)
    return client


def endpoint(dossier, suffix):
    return f'/api/v1/norms/{dossier.norme.pk}/{suffix}/'


def submit(dossier, client=None, **extra):
    client = client or api(dossier.member)
    return client.post(endpoint(dossier, 'technical-notes'), {
        'kind': 'OBSERVATION', 'content': 'Vérifier la clause 4.2.', 'base_version': dossier.version.pk, **extra,
    }, format='json')


def test_expert_submits_observation_recommendation_or_ras_without_editing(dossier):
    client = api(dossier.member)
    for kind in ('OBSERVATION', 'RECOMMENDATION', 'RAS'):
        response = submit(dossier, client, kind=kind, content='' if kind == 'RAS' else 'Avis argumenté')
        assert response.status_code == 201, response.data
        assert response.data['author'] == dossier.member.pk
    assert dossier.norme.versions.count() == 1
    dossier.version.refresh_from_db()
    assert dossier.version.content == 'Texte officiel'
    denied = client.post(endpoint(dossier, 'create_version'), {'title': 'Interdit', 'content': 'Modification directe'}, format='json')
    assert denied.status_code == 403
    assert client.post(endpoint(dossier, 'lock')).status_code == 403
    assert client.patch(f'/api/v1/norms/{dossier.norme.pk}/', {'description': 'Interdit'}, format='json').status_code == 403
    assert client.post(endpoint(dossier, 'rollback-version'), {'version_number': 1}).status_code == 403


def test_secretary_can_write_but_rapporteur_cannot(dossier):
    url = endpoint(dossier, 'create_version')
    data = {'title': 'Consolidée', 'content': 'Version consolidée après examen des avis.'}
    assert api(dossier.rapporteur).post(url, data, format='json').status_code == 403
    response = api(dossier.secretary).post(url, data, format='json')
    assert response.status_code == 201, response.data
    assert dossier.norme.versions.count() == 2


def test_secretary_authority_comes_from_designation_not_a_generic_expert_flag(dossier):
    dossier.secretary.user.is_expert = False
    dossier.secretary.user.save(update_fields=['is_expert'])
    response = api(dossier.secretary).post(endpoint(dossier, 'create_version'), {'title': 'Version du secrétaire', 'content': 'Rédaction habilitée.'}, format='json')
    assert response.status_code == 201, response.data


def test_consolidated_version_keeps_explicit_note_references(dossier):
    note_id = submit(dossier).data['id']
    response = api(dossier.secretary).post(endpoint(dossier, 'create_version'),
        {'title': 'Consolidation', 'content': 'Modification justifiée', 'technical_note_ids': [note_id]}, format='json')
    assert response.status_code == 201, response.data
    assert response.data['technical_note_ids'] == [note_id]


def test_late_editorial_save_cannot_overwrite_a_newer_base(dossier):
    url = endpoint(dossier, 'create_version')
    writer = api(dossier.secretary)
    first = writer.post(url, {'title':'Consolidation 1','content':'Texte consolidé 1',
        'base_version':dossier.version.pk}, format='json')
    assert first.status_code == 201, first.data
    stale = writer.post(url, {'title':'Consolidation tardive','content':'Ancien brouillon',
        'base_version':dossier.version.pk}, format='json')
    assert stale.status_code == 400
    assert dossier.norme.versions.count() == 2


def test_note_is_immutable_and_stale_version_is_rejected(dossier):
    response = submit(dossier)
    assert response.status_code == 201
    note = NormeTechnicalNote.objects.get(pk=response.data['id'])
    note.content = 'Écrasement interdit'
    with pytest.raises(ValidationError):
        note.save()
    NormeVersion.objects.create(norme=dossier.norme, version_number=2, title='V2', content='Deuxième')
    assert submit(dossier).status_code == 409


def test_structured_anchor_justification_references_and_whole_document_are_preserved(dossier):
    anchor = {'scope':'SELECTION','version_id':dossier.version.pk,'start':5,'end':13,
              'excerpt':'officiel','index':5,'length':8,'section_id':'article-1'}
    response = submit(dossier, kind='PROPOSITION_ADAPTATION', anchor=anchor,
        justification='Motif technique vérifiable.', references=[{'label':'Référence normative'}])
    assert response.status_code == 201, response.data
    assert response.data['anchor']['excerpt'] == 'officiel'
    assert response.data['justification'] == 'Motif technique vérifiable.'
    assert response.data['references'] == [{'label':'Référence normative'}]
    whole = submit(dossier, anchor={'scope':'DOCUMENT'}, kind='DEMANDE_CLARIFICATION')
    assert whole.status_code == 201, whole.data
    assert whole.data['anchor'] == {'scope':'DOCUMENT'}
    invalid = submit(dossier, anchor={'scope':'SELECTION','start':0,'end':0,'excerpt':''})
    assert invalid.status_code == 400


def test_submitted_note_notifies_only_secretary_and_correction_is_append_only(dossier):
    response = submit(dossier, justification='Motif initial.')
    assert response.status_code == 201, response.data
    note = NormeTechnicalNote.objects.get(pk=response.data['id'])
    notification = Notification.objects.get(user=dossier.secretary.user, notification_type='TECHNICAL_NOTE')
    assert notification.data['note_id'] == note.pk
    assert notification.data['norme_id'] == dossier.norme.pk
    assert not Notification.objects.filter(user=dossier.rapporteur.user, notification_type='TECHNICAL_NOTE').exists()
    correction_url = endpoint(dossier, f'technical-notes/{note.pk}/correct')
    denied = api(dossier.rapporteur).post(correction_url, {'content':'Nouvelle version', 'reason':'Correction'}, format='json')
    assert denied.status_code == 403
    corrected = api(dossier.member).post(correction_url,
        {'content':'Précision ajoutée après transmission.', 'reason':'Correction de formulation.'}, format='json')
    assert corrected.status_code == 200, corrected.data
    note.refresh_from_db()
    assert note.content == 'Précision ajoutée après transmission.'
    revision = NormeTechnicalNoteRevision.objects.get(note=note)
    assert revision.previous_content == 'Vérifier la clause 4.2.'
    assert revision.corrected_content == note.content
    assert revision.reason == 'Correction de formulation.'
    with pytest.raises(ValidationError):
        revision.delete()


def test_review_is_secretary_scoped_and_optimistic(dossier):
    note_id = submit(dossier).data['id']
    url = endpoint(dossier, f'technical-notes/{note_id}/review')
    body = {'revision': 0, 'resolution': 'RETAINED', 'response': 'Modification à intégrer dans la prochaine version.'}
    assert api(dossier.member).post(url, body, format='json').status_code == 403
    assert api(dossier.secretary).post(url, body, format='json').status_code == 200
    assert api(dossier.secretary).post(url, body, format='json').status_code == 409


def test_expired_assignment_cannot_submit(dossier):
    Affectation.objects.filter(expert=dossier.member).update(effective_from=timezone.localdate()-timedelta(days=2), effective_to=timezone.localdate()-timedelta(days=1))
    assert submit(dossier).status_code in (403, 404)


def test_inea_is_disabled_in_current_phase(dossier):
    client = api(dossier.secretary)
    assert client.get(endpoint(dossier, 'assistance-drafts')).status_code == 403
    assert client.post(endpoint(dossier, 'assistance-drafts'), {'purpose': 'CONSOLIDATION'}, format='json').status_code == 403
    assert client.get(endpoint(dossier, 'editorial-status')).data['capabilities']['can_use_inea'] is False


def test_inea_traceable_draft_and_human_review_do_not_apply_changes(dossier, settings):
    settings.INEA_ENABLED = True
    note_id = submit(dossier).data['id']
    client = api(dossier.secretary)
    response = client.post(endpoint(dossier, 'assistance-drafts'), {'purpose': 'CONSOLIDATION'}, format='json')
    assert response.status_code == 201, response.data
    assert response.data['generated_with_ai'] is False
    assert f'[NOTE-{note_id}]' in response.data['content']
    result = client.post(endpoint(dossier, f'assistance-drafts/{response.data["id"]}/review'),
        {'status': 'REVIEWED', 'comment': 'Sources et réserves contrôlées.'}, format='json')
    assert result.status_code == 200, result.data
    assert dossier.norme.versions.count() == 1
    dossier.norme.refresh_from_db()
    assert dossier.norme.status == 'DRAFT'


def test_inea_preserves_source_revision_and_external_provider_is_opt_in(dossier, settings):
    settings.INEA_ENABLED = True
    settings.INEA_EXTERNAL_AI_ENABLED = False
    client = api(dossier.secretary)
    assert client.post(endpoint(dossier, 'assistance-drafts'), {'purpose': 'CONSOLIDATION', 'use_ai': True}, format='json').status_code == 400
    response = client.post(endpoint(dossier, 'assistance-drafts'), {'purpose': 'REPORT'}, format='json')
    assert response.status_code == 201
    submit(dossier)
    assert client.post(endpoint(dossier, f'assistance-drafts/{response.data["id"]}/review'),
        {'status': 'REVIEWED', 'comment': 'Trop tard'}, format='json').status_code == 409
    assert api(dossier.member).post(endpoint(dossier, 'assistance-drafts'), {'purpose': 'CONSOLIDATION'}, format='json').status_code == 403
