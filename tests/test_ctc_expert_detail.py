import json
import uuid
from datetime import timedelta
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import ActivityAccessLog, ActivitySession, CTCMembership, CTM, TechnicalCell, WG
from apps.norms.models import Norme, NormeVersion, NormeReadVisit


class CTCExpertDetailTests(TestCase):
    def setUp(self):
        structure = Structure.objects.create(name='Institution', acronym='ITP', category='ADMIN')
        self.viewer = User.objects.create_user(username='coord', password='Test123!', is_ctc_staff=True)
        member = Expert.objects.create(user=self.viewer, structure=structure, status='ACTIVE')
        CTCMembership.objects.create(ctc=TechnicalCell.objects.create(name='CTC'), expert=member, role='COORDINATOR')
        self.target = Expert.objects.create(user=User.objects.create_user(username='auteur'), structure=structure,
                                           specialties='Géotechnique', status='ACTIVE')
        self.norm = Norme.all_objects.create(reference_number='DETAIL-1', title='Norme de contrôle',
                                            circuit_version='PHOENIX')
        self.version = NormeVersion.all_objects.create(norme=self.norm, version_number=1, title='V1',
            content='Version précise de cet auteur', version_author=self.target.user, summary='Correction des méthodes')
        NormeVersion.all_objects.create(norme=self.norm, version_number=2, title='V2',
                                       content='Autre auteur', version_author=self.viewer)
        ActivitySession.objects.create(user=self.target.user, device_id='test', last_seen_at=timezone.now(), active_seconds=3661)
        self.client.force_login(self.viewer)

    def test_profile_shows_own_editions_time_skills_and_exact_version_link(self):
        response = self.client.get(reverse('web:ctc_expert_detail', args=[self.target.pk]))
        self.assertContains(response, 'Géotechnique')
        self.assertContains(response, '1 h 01 min 01 s')
        self.assertContains(response, f'?version={self.version.pk}')
        self.assertContains(response, 'Correction des méthodes')
        self.assertNotContains(response, 'Autre auteur')
        self.assertTrue(ActivityAccessLog.objects.filter(viewer=self.viewer, target_expert=self.target).exists())
        reader = self.client.get(reverse('web:ctc_norme_read', args=[self.norm.pk]), {'version': self.version.pk})
        self.assertContains(reader, 'Version précise de cet auteur')

    def test_ctc_without_contribution_permission_cannot_see_time_or_editions(self):
        CTCMembership.objects.filter(expert__user=self.viewer).update(role='IT_ADMIN')
        response = self.client.get(reverse('web:ctc_expert_detail', args=[self.target.pk]))
        self.assertContains(response, 'Géotechnique')
        self.assertNotContains(response, 'Correction des méthodes')
        self.assertNotContains(response, '1 h 01 min')

    def test_embedded_norm_preserves_selected_version_and_access_rules(self):
        ctm = CTM.objects.create(number=1, name='Sous-commission de recette')
        wg = WG.objects.create(ctm=ctm, number=1, name='Groupe de recette')
        norm = Norme.all_objects.create(
            reference_number='LECTURE-CTC-1', title='Norme de recette', circuit_version='LEGACY', ctm=ctm, wg=wg,
        )
        version = NormeVersion.all_objects.create(norme=norm, version_number=1, title='Première version',
                                                 content='Passage de la version demandée')
        NormeVersion.all_objects.create(norme=norm, version_number=2, title='Deuxième version',
                                        content='Passage de la dernière version')
        url = reverse('web:ctc_norme_read', args=[norm.pk])
        embedded = self.client.get(url, {'embedded': '1', 'version': version.pk})
        self.assertContains(embedded, 'data-ctc-embedded-norm')
        self.assertContains(embedded, 'Passage de la version demandée')
        self.assertNotContains(embedded, 'Passage de la dernière version')
        self.assertEqual(embedded['X-Frame-Options'], 'SAMEORIGIN')
        self.assertNotContains(self.client.get(url), 'data-ctc-embedded-norm')
        phoenix = self.client.get(reverse('web:ctc_norme_read', args=[self.norm.pk]), {'embedded': '1'})
        self.assertContains(phoenix, 'data-ctc-embedded-norm')

    def test_ctc_analysis_compares_only_versions_of_the_requested_norm(self):
        url = reverse('web:ctc_norme_read', args=[self.norm.pk])
        response = self.client.get(url, {'history': 'versions'})
        self.assertEqual(response.status_code, 200)
        target, source = response.json()['results']
        result = self.client.get(url, {'history': 'diff', 'source': source['id'], 'target': target['id']})
        self.assertEqual(result.status_code, 200)
        changes = result.json()['diff_segments']
        self.assertTrue(any(segment['type'] == 'delete' for segment in changes))
        self.assertTrue(any(segment['type'] == 'insert' for segment in changes))
        other = Norme.all_objects.create(reference_number='DIFF-OTHER', title='Autre norme', circuit_version='PHOENIX')
        foreign = NormeVersion.all_objects.create(norme=other, version_number=1, title='Version étrangère')
        self.assertEqual(self.client.get(url, {'history': 'diff', 'source': source['id'], 'target': foreign.pk}).status_code, 404)
        self.client.force_login(self.target.user)
        self.assertEqual(self.client.get(url, {'history': 'versions'}).status_code, 403)

    def test_norm_reader_marks_person_only_after_sixty_active_seconds(self):
        ctm = CTM.objects.create(number=2, name='Sous-commission de mesure')
        wg = WG.objects.create(ctm=ctm, number=1, name='Groupe de mesure')
        norm = Norme.all_objects.create(reference_number='LECTURE-CTC-TEMPS', title='Mesure de lecture', circuit_version='LEGACY', ctm=ctm, wg=wg)
        url = reverse('web:ctc_norme_read', args=[norm.pk])
        visit_id = str(uuid.uuid4())
        started = timezone.now()
        def beat(seconds, visible):
            with patch('apps.norms.read_tracking.timezone.now', return_value=started + timedelta(seconds=seconds)):
                return self.client.post(url, json.dumps({'visit_id': visit_id, 'visible': visible}), content_type='application/json')
        for seconds in (0, 15, 30, 45):
            response = beat(seconds, True)
            self.assertEqual(response.status_code, 200)
            self.assertFalse(response.json()['read'])
        self.assertFalse(NormeReadVisit.objects.get(user=self.viewer, norme=norm).read_at)
        response = beat(60, True)
        self.assertTrue(response.json()['read'])
        self.assertEqual(response.json()['active_seconds'], 60)
        self.assertContains(self.client.get(url), 'coord')
        self.viewer.is_staff = True
        self.viewer.save(update_fields=['is_staff'])
        readers = self.client.get(f'/api/v1/norms/{norm.pk}/reading/')
        self.assertEqual(readers.status_code, 200)
        self.assertEqual(readers.json()['count'], 1)
        self.client.force_login(self.target.user)
        self.assertEqual(beat(75, True).status_code, 403)
        self.assertEqual(self.client.get(f'/api/v1/norms/{norm.pk}/reading/').status_code, 404)

    def test_non_ctc_and_anonymous_cannot_read_profile_or_cv(self):
        urls = [reverse('web:ctc_expert_detail', args=[self.target.pk]), reverse('web:ctc_expert_cv', args=[self.target.pk])]
        self.client.force_login(self.target.user)
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 403)
        self.client.logout()
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_cv_protected_stream_and_missing_file(self):
        url = reverse('web:ctc_expert_cv', args=[self.target.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        with TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            self.target.cv = SimpleUploadedFile('cv.pdf', b'%PDF-1.4 CV')
            self.target.save()
            response = self.client.get(url)
            self.assertEqual(response['Content-Type'], 'application/pdf')
            self.assertIn('inline', response['Content-Disposition'])
            self.assertIn('no-store', response['Cache-Control'])
            self.assertEqual(b''.join(response.streaming_content), b'%PDF-1.4 CV')
            self.target.cv.storage.delete(self.target.cv.name)
            self.assertEqual(self.client.get(url).status_code, 404)
