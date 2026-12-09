from django.core import mail
from rest_framework import status
from rest_framework.test import APITestCase

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import Affectation, CTM, WG
from apps.mobileapp.models import Notification
from apps.norms.models import Norme


class WorkingGroupNormNotificationTest(APITestCase):
    def setUp(self):
        self.structure = Structure.objects.create(name='Structure Notifications', category='administrative')
        self.ctm = CTM.objects.create(number=77, name='CTM Notifications', description='Test')
        self.wg = WG.objects.create(ctm=self.ctm, number=7, name='GT Notifications')
        self.other_ctm = CTM.objects.create(number=78, name='CTM Hors périmètre', description='Test')
        self.other_wg = WG.objects.create(ctm=self.other_ctm, number=8, name='GT Hors périmètre')

        self.author = self._expert('auteur', 'auteur@example.com')
        self.member = self._expert('membre', 'membre@example.com', wg=self.wg)
        self.outsider = self._expert('externe', 'externe@example.com', wg=self.other_wg)

        self.client.force_authenticate(user=self.author.user)

    def _expert(self, username, email, wg=None):
        user = User.objects.create_user(
            username=username,
            email=email,
            password='testpass123',
            is_expert=True,
        )
        expert = Expert.objects.create(user=user, structure=self.structure, status='ACTIVE')
        Affectation.objects.create(expert=expert, ctm=wg.ctm if wg else self.ctm, wg=wg)
        return expert

    def _create_norme(self):
        response = self.client.post('/api/v1/norms/', {
            'title': 'Norme notifications GT',
            'description': 'Test',
            'reference_number': 'NOTIF-GT-001',
            'ctm': self.ctm.id,
            'wg': self.wg.id,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        return Norme.objects.get(pk=response.data['id'])

    def test_creation_notifies_working_group_members_only(self):
        mail.outbox = []
        norme = self._create_norme()

        notifications = Notification.objects.filter(notification_type='NORM_UPDATE')
        self.assertEqual(notifications.count(), 1)
        notification = notifications.get()
        self.assertEqual(notification.user, self.member.user)
        self.assertEqual(notification.data['norme_id'], norme.pk)
        self.assertIn('mode=edit', notification.data['action_url'])

        self.assertTrue(any(self.member.user.email in message.to for message in mail.outbox))
        self.assertFalse(any(self.author.user.email in message.to for message in mail.outbox))
        self.assertFalse(any(self.outsider.user.email in message.to for message in mail.outbox))

    def test_new_version_notifies_working_group_members(self):
        norme = self._create_norme()
        Notification.objects.all().delete()
        mail.outbox = []

        first = self.client.post(f'/api/v1/norms/{norme.pk}/create_version/', {
            'title': norme.title,
            'content': 'Contenu de la version initiale.',
        }, format='json')
        self.assertEqual(first.status_code, status.HTTP_201_CREATED, first.data)
        self.assertEqual(first.data['version_number'], 1)
        self.assertEqual(Notification.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

        second = self.client.post(f'/api/v1/norms/{norme.pk}/create_version/', {
            'title': norme.title,
            'content': 'Contenu de la deuxième version.',
        }, format='json')
        self.assertEqual(second.status_code, status.HTTP_201_CREATED, second.data)
        self.assertEqual(second.data['version_number'], 2)

        notifications = Notification.objects.filter(notification_type='NORM_UPDATE')
        self.assertEqual(notifications.count(), 1)
        notification = notifications.get()
        self.assertEqual(notification.user, self.member.user)
        self.assertEqual(notification.data['version_number'], 2)
        self.assertIn('version=2', notification.data['action_url'])
        self.assertTrue(any(self.member.user.email in message.to for message in mail.outbox))
