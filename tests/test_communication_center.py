import uuid
from unittest.mock import patch

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from apps.governance.models import AffectationSousCommission, GroupeCible, Organe, OrganisationVersion
from apps.messaging.communication_models import (
    CommunicationAttachment,
    CommunicationCampaign,
    CommunicationDeliveryAttempt,
    CommunicationRecipient,
    CommunicationVersion,
)
from apps.messaging.communication_services import (
    build_campaign_recipients,
    deliver_communication_emails,
    retry_failed,
    send_campaign,
    send_test,
    submit_for_approval,
    approve,
)
from apps.messaging.models import CommuniqueOfficiel


@pytest.fixture
def setup_communication(user_factory, expert_factory, settings, tmp_path):
    settings.ST_COMMUNICATIONS_ROOT = tmp_path / 'private'
    settings.COMMUNICATION_TEST_EMAILS = 'interne@cnetp.cd'
    settings.DEBUG = False
    admin = user_factory(username='comm-admin', email='admin@cnetp.cd', is_staff=True, is_superuser=True)
    author = user_factory(username='comm-author', email='author@cnetp.cd', is_staff=True, is_superuser=True)
    approver = user_factory(username='comm-approver', email='approver@cnetp.cd', is_staff=True, is_superuser=True)
    catalog = OrganisationVersion.objects.create(code='comm-catalog', name='Catalogue', source_document='Test', status='VALIDATED')
    sc = Organe.objects.create(version=catalog, code='SC-COMM', name='Sous-commission communication', type='SC', status='VALIDATED', source_reference='Test')
    gt = GroupeCible.objects.create(sc=sc, code='GT-COMM', name='Groupe communication', activity='PRODUCTION', source_reference='Test')

    def expert(name, email=None):
        return expert_factory(user=user_factory(username=name, email=email if email is not None else f'{name}@example.invalid'))

    def assign(member, status='MIGRATED'):
        return AffectationSousCommission.objects.create(
            version=catalog,
            expert=member,
            sc=sc,
            source_key=uuid.uuid4().hex,
            batch_reference='TEST',
            source_kind='REPORT_PROPOSAL',
            source_database_sha256='a' * 64,
            migration_reference='Test',
            status=status,
            effective_from=timezone.localdate(),
            source_snapshot={'test': True},
        )

    return {'admin': admin, 'author': author, 'approver': approver, 'sc': sc, 'gt': gt,
            'catalog': catalog, 'expert': expert, 'assign': assign}


def make_campaign(actor, **overrides):
    values = {
        'kind': CommunicationCampaign.Kind.NOTE_INFORMATION,
        'title': 'Note de test',
        'subject': 'Objet de test',
        'sender_name': 'CNE-ITP',
        'body_html': '<p>Contenu institutionnel de test.</p>',
        'body_text': 'Contenu institutionnel de test.',
        'requires_approval': True,
        'audience': {},
        'created_by': actor,
        'updated_by': actor,
    }
    values.update(overrides)
    return CommunicationCampaign.objects.create(**values)


def audience_for(*users):
    return {'manual_entries': [str(user.pk) for user in users]}


@pytest.mark.django_db
def test_console_access_requires_console_membership(setup_communication, client, user_factory):
    outsider = user_factory(username='outside-console', email='outside@cnetp.cd')
    client.force_login(outsider)
    assert client.get(reverse('console:communications')).status_code == 403
    client.force_login(setup_communication['admin'])
    assert client.get(reverse('console:communications')).status_code == 200
    assert client.get(reverse('console:communication_create')).status_code == 200


@pytest.mark.django_db
def test_create_edit_and_attach_pdf(setup_communication, client):
    client.force_login(setup_communication['admin'])
    response = client.post(reverse('console:communication_create'), {
        'kind': CommunicationCampaign.Kind.COMMUNIQUE_OFFICIEL,
        'title': 'Communiqué de test',
        'subject': 'Objet officiel',
        'sender_name': 'Secrétariat technique',
        'body_html': '<p>Corps initial.</p>',
        'body_text': 'Corps initial.',
        'requires_approval': 'on',
    })
    assert response.status_code == 302
    campaign = CommunicationCampaign.objects.get()
    assert campaign.status == CommunicationCampaign.Status.DRAFT

    response = client.post(reverse('console:communication_edit', args=[campaign.reference]), {
        'kind': campaign.kind,
        'title': 'Communiqué de test modifié',
        'subject': 'Objet officiel modifié',
        'sender_name': campaign.sender_name,
        'body_html': '<p>Corps modifié.</p>',
        'body_text': 'Corps modifié.',
        'requires_approval': 'on',
    })
    assert response.status_code == 302
    campaign.refresh_from_db()
    assert campaign.title == 'Communiqué de test modifié'

    pdf = SimpleUploadedFile('note.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
    response = client.post(reverse('console:communication_attachments', args=[campaign.reference]), {'files': pdf})
    assert response.status_code == 302
    assert campaign.attachments.count() == 1
    attachment = campaign.attachments.get()
    assert attachment.original_filename == 'note.pdf'
    assert attachment.sha256
    assert attachment.file.storage.exists(attachment.file.name)

    bad = SimpleUploadedFile('malware.exe', b'MZ')
    client.post(reverse('console:communication_attachments', args=[campaign.reference]), {'files': bad})
    assert campaign.attachments.count() == 1


@pytest.mark.django_db
def test_official_number_only_for_official_kind(setup_communication):
    author = setup_communication['author']
    approver = setup_communication['approver']
    recipient = setup_communication['expert']('recipient-note')
    note = make_campaign(author, audience=audience_for(recipient.user))
    submit_for_approval(note, author)
    approve(note, approver)
    note.refresh_from_db()
    assert note.official_communique_id is None

    official = make_campaign(author, kind=CommunicationCampaign.Kind.COMMUNIQUE_OFFICIEL, title='Communiqué officiel', audience=audience_for(recipient.user))
    submit_for_approval(official, author)
    approve(official, approver)
    official.refresh_from_db()
    assert official.official_communique_id
    assert official.official_communique.numero > 0
    assert CommuniqueOfficiel.objects.count() == 1


@pytest.mark.django_db
def test_audience_deduplicates_and_reports_invalid_addresses(setup_communication):
    admin = setup_communication['admin']
    first = setup_communication['expert']('first', email='same@example.invalid')
    second = setup_communication['expert']('second', email='same@example.invalid')
    invalid = setup_communication['expert']('invalid', email='adresse-invalide')
    campaign = make_campaign(admin, audience=audience_for(first.user, second.user, invalid.user))
    report = build_campaign_recipients(campaign, admin)
    assert report['retained_count'] == 2
    assert report['excluded_count'] == 1
    assert report['warning_count'] == 1
    assert campaign.recipients.count() == 2
    assert campaign.recipients.filter(email='same@example.invalid').count() == 1
    assert any('Doublon' in item['reason'] or 'déjà retenue' in item['reason'] for item in report['excluded'])


@pytest.mark.django_db
def test_submit_approve_send_once_and_preserve_snapshot(setup_communication, mailoutbox):
    admin = setup_communication['admin']
    author = setup_communication['author']
    approver = setup_communication['approver']
    recipient = setup_communication['expert']('receiver', email='receiver@example.invalid')
    setup_communication['assign'](recipient)
    campaign = make_campaign(author, audience={'sc_ids': [setup_communication['sc'].pk]})
    pdf = SimpleUploadedFile('dossier.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
    campaign.attachments.create(
        original_filename='dossier.pdf', mime='application/pdf', size=len(b'%PDF-1.4\n%%EOF'),
        sha256='a' * 64, file=pdf, uploaded_by=author, created_by=author, updated_by=author,
    )
    submit_for_approval(campaign, author)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.PENDING_APPROVAL
    assert campaign.versions.count() == 1
    approve(campaign, approver)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.APPROVED

    send_campaign(campaign, approver, confirm=True)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.QUEUED
    assert campaign.sent_subject == campaign.subject
    assert len(campaign.sent_attachment_manifest) == 1
    deliver_communication_emails(campaign.pk)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.SENT
    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == ['receiver@example.invalid']
    assert mailoutbox[0].cc == []
    assert mailoutbox[0].bcc == []
    assert mailoutbox[0].attachments[0][0] == 'dossier.pdf'

    original_sent_body = campaign.sent_body_html
    CommunicationCampaign.objects.filter(pk=campaign.pk).update(body_html='<p>Modifié après envoi.</p>')
    campaign.refresh_from_db()
    assert campaign.sent_body_html == original_sent_body
    assert campaign.sent_version.body_html == original_sent_body

    deliver_communication_emails(campaign.pk)
    assert len(mailoutbox) == 1
    assert campaign.recipients.get().status == CommunicationRecipient.Status.SENT


@pytest.mark.django_db
def test_provider_failure_then_retry_without_double_send(setup_communication, mailoutbox):
    admin = setup_communication['admin']
    recipient = setup_communication['expert']('receiver-retry', email='retry@example.invalid')
    campaign = make_campaign(admin, requires_approval=False, audience=audience_for(recipient.user))
    send_campaign(campaign, admin, confirm=True)
    with patch('apps.messaging.communication_services.EmailMultiAlternatives.send', side_effect=RuntimeError('SMTP indisponible')):
        deliver_communication_emails(campaign.pk)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.FAILED
    assert campaign.recipients.get().status == CommunicationRecipient.Status.FAILED
    assert len(mailoutbox) == 0

    retry_failed(campaign, admin)
    deliver_communication_emails(campaign.pk)
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.SENT
    assert len(mailoutbox) == 1
    assert list(CommunicationDeliveryAttempt.objects.values_list('outcome', flat=True)) == ['FAILED', 'SENT']
    deliver_communication_emails(campaign.pk)
    assert len(mailoutbox) == 1


@pytest.mark.django_db
def test_test_send_is_restricted_and_does_not_change_status(setup_communication, mailoutbox):
    admin = setup_communication['admin']
    campaign = make_campaign(admin, requires_approval=False)
    assert send_test(campaign, admin, admin.email) == admin.email
    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == [admin.email]
    assert mailoutbox[0].subject.startswith('[TEST]')
    with pytest.raises(ValidationError):
        send_test(campaign, admin, 'externe@example.com')
    campaign.refresh_from_db()
    assert campaign.status == CommunicationCampaign.Status.DRAFT
    assert campaign.test_email == admin.email


@pytest.mark.django_db
def test_send_requires_explicit_confirmation(setup_communication):
    admin = setup_communication['admin']
    recipient = setup_communication['expert']('receiver-confirm', email='confirm@example.invalid')
    campaign = make_campaign(admin, requires_approval=False, audience=audience_for(recipient.user))
    with pytest.raises(ValidationError):
        send_campaign(campaign, admin, confirm=False)
    assert campaign.status == CommunicationCampaign.Status.DRAFT


@pytest.mark.django_db
def test_archive_search_export_and_attachment_permissions(setup_communication, client, mailoutbox):
    admin = setup_communication['admin']
    recipient = setup_communication['expert']('receiver-archive', email='archive@example.invalid')
    outsider = setup_communication['expert']('receiver-outsider', email='outsider@example.invalid')
    campaign = make_campaign(admin, requires_approval=False, title='Archive recherchable', audience=audience_for(recipient.user))
    pdf = SimpleUploadedFile('archive.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
    attachment = campaign.attachments.create(
        original_filename='archive.pdf', mime='application/pdf', size=len(b'%PDF-1.4\n%%EOF'),
        sha256='b' * 64, file=pdf, uploaded_by=admin, created_by=admin, updated_by=admin,
    )
    send_campaign(campaign, admin, confirm=True)
    deliver_communication_emails(campaign.pk)

    client.force_login(admin)
    response = client.get(reverse('console:communication_archive'), {'q': 'Archive recherchable'})
    assert response.status_code == 200
    assert b'Archive recherchable' in response.content
    export = client.get(reverse('console:communication_archive_export'), {'q': 'Archive recherchable'})
    assert export.status_code == 200
    assert export['Content-Type'].startswith('text/csv')
    assert b'Archive recherchable' in export.content

    download_url = reverse('console:communication_attachment_download', args=[campaign.reference, attachment.pk])
    client.force_login(recipient.user)
    assert client.get(download_url).status_code == 200
    assert client.get(reverse('console:communication_detail', args=[campaign.reference])).status_code == 403
    client.force_login(outsider.user)
    assert client.get(download_url).status_code == 403
