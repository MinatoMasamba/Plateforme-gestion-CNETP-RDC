"""Accès administrateur aux seules lectures confirmées des normes."""
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from apps.norms.models import Norme, NormeReadVisit


@pytest.mark.django_db
def test_norm_readings_are_visible_in_console_and_read_only_in_django_admin(client):
    User = get_user_model()
    admin = User.objects.create_superuser(username='norm-read-admin', email='norm-read-admin@example.invalid', password='Test123!')
    reader = User.objects.create_user(username='norm-reader', email='norm-reader@example.invalid', password='Test123!')
    norm = Norme.all_objects.create(reference_number='LECTURE-ADMIN-1', title='=Titre de contrôle', circuit_version='PHOENIX')
    NormeReadVisit.objects.create(user=reader, norme=norm, active_seconds=65, read_at=timezone.now())
    NormeReadVisit.objects.create(user=admin, norme=norm, active_seconds=15)
    client.force_login(admin)
    home = client.get(reverse('console:home'))
    assert home.status_code == 200
    assert 'Lectures mesurées des normes' in home.content.decode()
    listing = client.get(reverse('console:norm_readers'))
    assert listing.status_code == 200
    assert b'LECTURE-ADMIN-1' in listing.content
    assert b'norm-reader' in listing.content
    assert b'norm-read-admin' not in listing.content.split(b'<tbody>')[-1].split(b'</tbody>')[0]
    csv_response = client.get(reverse('console:norm_readers'), {'export': 'csv', 'q': 'LECTURE-ADMIN-1'})
    assert csv_response.status_code == 200
    assert "'=Titre de contrôle" in csv_response.content.decode('utf-8-sig')
    assert b'norm-reader' in csv_response.content
    assert client.get(reverse('admin:norms_normereadvisit_changelist')).status_code == 200
    assert client.get(reverse('admin:norms_normereadvisit_add')).status_code == 403
    client.force_login(reader)
    assert client.get(reverse('console:norm_readers')).status_code == 403
