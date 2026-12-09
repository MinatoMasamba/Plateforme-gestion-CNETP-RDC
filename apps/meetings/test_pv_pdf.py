from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import CTM, WG
from apps.meetings.models import ProcessusVerbaux, Reunion


def _user(username):
    return User.objects.create_user(
        username=username, email=f'{username}@cnetp.cd', password='secret12345',
    )


def _expert(username, structure):
    return Expert.objects.create(
        user=_user(username), structure=structure, status='ACTIVE',
    )


@pytest.fixture
def pv_context(db):
    structure = Structure.objects.create(
        name='Structure PV PDF', acronym='PVP', category='ADMIN',
    )
    ctm = CTM.objects.create(
        name='CTM PV PDF', number=1, description='CTM de test',
    )
    wg = WG.objects.create(ctm=ctm, name='GT PV PDF', number=1)
    manager = _expert('pv_manager', structure)
    meeting = Reunion.objects.create(
        type='WG',
        titre='Réunion PV PDF',
        wg=wg,
        date=timezone.now() + timedelta(minutes=5),
        mode='PRESENTIEL',
        status='COMPLETED',
        organisateur=manager,
    )
    pv = ProcessusVerbaux.objects.create(
        reunion=meeting,
        titre='Procès-verbal de test',
        contenu='Contenu du procès-verbal.',
        nombre_presents=1,
        nombre_absents=0,
        quorum_atteint=True,
    )
    return manager, pv


@pytest.mark.django_db
def test_pv_pdf_endpoint_returns_pdf(pv_context):
    manager, pv = pv_context
    client = APIClient()
    client.force_authenticate(manager.user)

    response = client.get(f'/api/v1/pv/{pv.pk}/pdf/')

    assert response.status_code == 200
    assert response['Content-Type'] == 'application/pdf'
    assert response.content[:4] == b'%PDF'
    assert f'PV-{pv.pk}.pdf' in response['Content-Disposition']


@pytest.mark.django_db
def test_pv_pdf_is_scoped_to_accessible_meetings(pv_context):
    _manager, pv = pv_context
    outsider = _user('pv_outsider')
    client = APIClient()
    client.force_authenticate(outsider)

    response = client.get(f'/api/v1/pv/{pv.pk}/pdf/')

    assert response.status_code == 404
