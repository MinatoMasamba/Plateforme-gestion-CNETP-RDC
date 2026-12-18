from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from rest_framework.test import APIClient

from apps.experts.models import Expert, Structure
from apps.governance.models import CTM, WG
from apps.mobileapp.models import Notification
from apps.norms.models import Norme, NormeVersion


class NormIntakeTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        structure = Structure.objects.create(name='Structure admission', category='administrative')
        self.creator = user_model.objects.create_user(username='creator_intake', email='creator@example.test', password='test', is_expert=True)
        self.secretary = user_model.objects.create_user(username='secretary_intake', email='secretary@example.test', password='test', is_expert=True)
        self.peer = user_model.objects.create_user(username='peer_intake', email='peer@example.test', password='test', is_expert=True)
        self.creator_expert = Expert.objects.create(user=self.creator, structure=structure, status='ACTIVE')
        secretary_expert = Expert.objects.create(user=self.secretary, structure=structure, status='ACTIVE')
        peer_expert = Expert.objects.create(user=self.peer, structure=structure, status='ACTIVE')
        self.ctm = CTM.objects.create(number=97, name='CTM admission', description='Test', scientific_president=self.creator_expert)
        self.wg = WG.objects.create(ctm=self.ctm, number=97, name='WG admission', secretary=secretary_expert, rapporteur=peer_expert)
        self.api = APIClient()

    def _create(self):
        self.api.force_authenticate(self.creator)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.api.post('/api/v1/norms/', {
                'reference_number': 'NCD-INTAKE-97', 'title': 'Soumission contrôlée',
                'description': 'Texte à examiner', 'ctm': self.ctm.pk, 'wg': self.wg.pk,
                'is_public': True,
            }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        return Norme.objects.get(pk=response.data['id'])

    def test_submit_private_then_accept(self):
        norme = self._create()
        self.assertEqual(norme.intake_status, 'PENDING')
        self.assertFalse(norme.is_public)
        self.assertTrue(Notification.objects.filter(user=self.secretary, notification_type='NORM_SUBMISSION').exists())
        self.assertTrue(any('NCD-INTAKE-97' in message.subject for message in mail.outbox))

        initial = self.api.post(f'/api/v1/norms/{norme.pk}/create_version/', {
            'title': 'Version initiale', 'content': 'Contenu privé à examiner',
        }, format='multipart')
        self.assertIn(initial.status_code, (200, 201), initial.data)
        self.assertEqual(norme.versions.count(), 1)

        self.api.force_authenticate(self.peer)
        self.assertEqual(self.api.get(f'/api/v1/norms/{norme.pk}/').status_code, 404)
        self.assertFalse(any(row['id'] == norme.pk for row in self.api.get('/api/v1/norms/').data['results']))
        self.assertEqual(self.api.get(f'/api/v1/norm-versions/{norme.versions.first().pk}/').status_code, 404)
        self.assertEqual(self.api.post(f'/api/v1/norms/{norme.pk}/review-intake/', {'decision': 'ACCEPTED'}).status_code, 404)

        self.api.force_authenticate(self.secretary)
        self.assertEqual(self.api.get(f'/api/v1/norms/{norme.pk}/').status_code, 200)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.api.post(f'/api/v1/norms/{norme.pk}/review-intake/', {'decision': 'ACCEPTED'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        norme.refresh_from_db()
        self.assertEqual(norme.intake_status, 'ACCEPTED')
        self.assertFalse(norme.is_public)
        self.api.force_authenticate(self.peer)
        self.assertEqual(self.api.get(f'/api/v1/norms/{norme.pk}/').status_code, 200)

    def test_reject_archives_and_only_creator_library_displays_it(self):
        norme = self._create()
        NormeVersion.objects.create(norme=norme, version_number=1, title='Initiale', content='Contenu importé')
        self.client.force_login(self.secretary)
        detail = self.client.get(f'/app/normes-a-valider/{norme.pk}/')
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, 'Contenu importé')
        self.assertContains(detail, 'Accepter la norme')
        self.assertContains(detail, 'Refuser la norme')
        self.api.force_authenticate(self.secretary)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.api.post(f'/api/v1/norms/{norme.pk}/review-intake/', {'decision': 'REJECTED', 'reason': 'Document incomplet'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        norme.refresh_from_db()
        self.assertEqual((norme.intake_status, norme.status), ('REJECTED', 'ARCHIVED'))
        self.api.force_authenticate(self.creator)
        self.assertEqual(self.api.get(f'/api/v1/norms/{norme.pk}/').status_code, 404)
        self.client.force_login(self.creator)
        library = self.client.get('/app/mes-activites/')
        self.assertContains(library, 'Refusée · archivée')
        self.assertContains(library, 'Document incomplet')
        self.client.force_login(self.peer)
        self.assertNotContains(self.client.get('/app/mes-activites/'), 'Soumission contrôlée')
