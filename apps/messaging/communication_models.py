"""Centre de communication officielle : campagnes, versions, pièces jointes et suivi."""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel

from .dispatch_models import DispatchPrivateStorage


def communication_attachment_path(instance, filename):
    return f"communications/{instance.campaign_id}/{uuid.uuid4().hex}-{filename}"


class CommunicationTemplate(BaseModel):
    """Modèle documentaire institutionnel réutilisable (COUR-01, GUIDE-01, RAP-01)."""

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    subject_template = models.CharField(max_length=250, blank=True)
    html_body = models.TextField(blank=True)
    text_body = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'messaging_communication_template'
        verbose_name = "Modèle de communication"
        verbose_name_plural = "Modèles de communication"
        ordering = ['sort_order', 'code']

    def __str__(self):
        return f"{self.code} — {self.name}"


class CommunicationCampaign(BaseModel):
    """Communication institutionnelle : brouillon, validation, envoi et archive."""

    class Kind(models.TextChoices):
        COMMUNIQUE_OFFICIEL = 'COMMUNIQUE_OFFICIEL', 'Communiqué officiel numéroté'
        NOTE_INFORMATION = 'NOTE_INFORMATION', "Note d'information"
        CONVOCATION = 'CONVOCATION', 'Convocation'
        RAPPEL = 'RAPPEL', 'Rappel'
        MESSAGE_TECHNIQUE = 'MESSAGE_TECHNIQUE', 'Message technique'
        ANNONCE_FORMATION = 'ANNONCE_FORMATION', 'Annonce de formation'
        TRANSMISSION_DOCUMENTS = 'TRANSMISSION_DOCUMENTS', 'Transmission de documents'

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Enregistré'
        PENDING_APPROVAL = 'PENDING_APPROVAL', "En attente d'approbation"
        APPROVED = 'APPROVED', 'Approuvé'
        QUEUED = 'QUEUED', "En file d'envoi"
        SENDING = 'SENDING', 'En cours d’envoi'
        SENT = 'SENT', 'Envoyé et accepté par le fournisseur'
        PARTIAL = 'PARTIAL', 'Partiellement envoyé'
        FAILED = 'FAILED', 'Échec'
        CANCELLED = 'CANCELLED', 'Annulé'

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    kind = models.CharField(max_length=32, choices=Kind.choices, default=Kind.NOTE_INFORMATION)
    title = models.CharField(max_length=250)
    subject = models.CharField(max_length=250)
    sender_name = models.CharField(max_length=160, blank=True)
    body_html = models.TextField(blank=True)
    body_text = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    requires_approval = models.BooleanField(default=True)
    template = models.ForeignKey(CommunicationTemplate, null=True, blank=True, on_delete=models.SET_NULL, related_name='campaigns')
    official_communique = models.ForeignKey('messaging.CommuniqueOfficiel', null=True, blank=True, on_delete=models.PROTECT, related_name='communication_campaigns')
    organisation_version = models.ForeignKey('governance.OrganisationVersion', null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_campaigns')
    audience = models.JSONField(default=dict, blank=True)
    audience_report = models.JSONField(default=dict, blank=True)
    test_email = models.EmailField(blank=True)
    test_sent_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_submissions')
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_approvals')
    queued_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    sent_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_sends')
    last_error = models.TextField(blank=True)
    sent_subject = models.CharField(max_length=250, blank=True)
    sent_body_html = models.TextField(blank=True)
    sent_body_text = models.TextField(blank=True)
    sent_snapshot_at = models.DateTimeField(null=True, blank=True)
    sent_version = models.ForeignKey('messaging.CommunicationVersion', null=True, blank=True, on_delete=models.PROTECT, related_name='sent_for_campaigns')
    sent_attachment_manifest = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = 'messaging_communication_campaign'
        verbose_name = "Communication officielle"
        verbose_name_plural = "Communications officielles"
        ordering = ['-created_at']
        permissions = [
            ('approve_communicationcampaign', 'Peut approuver une communication'),
            ('send_communicationcampaign', 'Peut déclencher un envoi collectif'),
            ('archive_communicationcampaign', 'Peut consulter les archives de communication'),
        ]
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['kind', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_kind_display()} — {self.title}"

    @property
    def is_official(self):
        return self.kind == self.Kind.COMMUNIQUE_OFFICIEL

    @property
    def official_number(self):
        return self.official_communique.numero if self.official_communique_id else None

    @property
    def official_number_label(self):
        return self.official_communique.numero_label if self.official_communique_id else ''

    def clean(self):
        super().clean()
        if self.official_communique_id and not self.is_official:
            raise ValidationError("Un numéro de communiqué officiel est réservé au type « Communiqué officiel ».")
        if self.is_official and self.status in {self.Status.APPROVED, self.Status.QUEUED, self.Status.SENDING, self.Status.SENT, self.Status.PARTIAL} and not self.official_communique_id:
            raise ValidationError("Un communiqué officiel doit recevoir un numéro avant sa diffusion.")


class CommunicationVersion(BaseModel):
    """Version figée d’un contenu ; la version envoyée ne peut plus être modifiée."""

    campaign = models.ForeignKey(CommunicationCampaign, on_delete=models.CASCADE, related_name='versions')
    version_number = models.PositiveIntegerField()
    title = models.CharField(max_length=250)
    subject = models.CharField(max_length=250)
    body_html = models.TextField(blank=True)
    body_text = models.TextField(blank=True)
    change_note = models.CharField(max_length=300, blank=True)

    class Meta:
        db_table = 'messaging_communication_version'
        verbose_name = "Version de communication"
        verbose_name_plural = "Versions de communication"
        ordering = ['-version_number']
        constraints = [
            models.UniqueConstraint(fields=['campaign', 'version_number'], name='unique_communication_version'),
        ]

    def __str__(self):
        return f"{self.campaign.title} — v{self.version_number}"

    def save(self, *args, **kwargs):
        if self.pk and self.campaign.sent_version_id == self.pk:
            raise ValidationError("La version effectivement envoyée est immuable.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.campaign.sent_version_id == self.pk:
            raise ValidationError("La version effectivement envoyée ne peut pas être supprimée.")
        return super().delete(*args, **kwargs)


class CommunicationAttachment(BaseModel):
    """Pièce jointe privée, contrôlée et liée à une campagne."""

    campaign = models.ForeignKey(CommunicationCampaign, on_delete=models.CASCADE, related_name='attachments')
    version = models.ForeignKey(CommunicationVersion, null=True, blank=True, on_delete=models.SET_NULL, related_name='attachments')
    file = models.FileField(upload_to=communication_attachment_path, storage=DispatchPrivateStorage())
    original_filename = models.CharField(max_length=255)
    mime = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField(default=0)
    sha256 = models.CharField(max_length=64, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_attachments')

    class Meta:
        db_table = 'messaging_communication_attachment'
        verbose_name = "Pièce jointe de communication"
        verbose_name_plural = "Pièces jointes de communication"
        ordering = ['created_at']

    def __str__(self):
        return self.original_filename


class CommunicationRecipient(BaseModel):
    """Destinataire retenu, avec un instantané de son adresse au moment de l’envoi."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        SENDING = 'SENDING', 'En cours'
        SENT = 'SENT', 'Envoyé'
        FAILED = 'FAILED', 'Échec'
        SKIPPED = 'SKIPPED', 'Ignoré (adresse absente ou invalide)'
        EXCLUDED = 'EXCLUDED', 'Exclu'

    campaign = models.ForeignKey(CommunicationCampaign, on_delete=models.CASCADE, related_name='recipients')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_receipts')
    name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    reason = models.CharField(max_length=300, blank=True)
    source = models.CharField(max_length=80, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'messaging_communication_recipient'
        verbose_name = "Destinataire de communication"
        verbose_name_plural = "Destinataires de communication"
        ordering = ['pk']
        indexes = [
            models.Index(fields=['campaign', 'status']),
        ]

    def __str__(self):
        return f"{self.name or self.email} ({self.get_status_display()})"


class CommunicationDeliveryAttempt(models.Model):
    """Historique de chaque tentative d’envoi, sans doublon."""

    recipient = models.ForeignKey(CommunicationRecipient, on_delete=models.CASCADE, related_name='delivery_attempts')
    number = models.PositiveSmallIntegerField()
    outcome = models.CharField(max_length=20)
    error = models.TextField(blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'messaging_communication_delivery_attempt'
        verbose_name = "Tentative d'envoi de communication"
        verbose_name_plural = "Tentatives d'envoi de communication"
        ordering = ['recipient_id', 'number']
        constraints = [
            models.UniqueConstraint(fields=['recipient', 'number'], name='unique_communication_attempt'),
        ]


class CommunicationEvent(models.Model):
    """Journal immuable des actions du centre de communication."""

    campaign = models.ForeignKey(CommunicationCampaign, on_delete=models.CASCADE, related_name='events')
    kind = models.CharField(max_length=40)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='communication_events')
    detail = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'messaging_communication_event'
        verbose_name = "Événement de communication"
        verbose_name_plural = "Événements de communication"
        ordering = ['created_at']
