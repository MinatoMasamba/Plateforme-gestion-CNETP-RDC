"""Modèles de l'agent de réponse automatique aux e-mails des experts.

Cette application ne remplace pas la messagerie existante : elle ajoute une
couche d'intelligence au-dessus. Les e-mails sortants réutilisent la
configuration SMTP de Django ; les modèles ci-dessous conservent la trace
complète de la réception, du filtrage, de la génération et de l'envoi.
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel


class EmailThread(BaseModel):
    """Fil de conversation regroupant les échanges d'un expert sur un sujet."""

    thread_key = models.CharField(max_length=255, unique=True)
    expert = models.ForeignKey(
        'experts.Expert', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='email_threads',
    )
    subject = models.CharField(max_length=500, blank=True)
    last_activity = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Fil e-mail"
        verbose_name_plural = "Fils e-mail"
        ordering = ['-last_activity', '-pk']
        indexes = [
            models.Index(fields=['expert', 'last_activity']),
        ]

    def __str__(self):
        return self.subject[:80] or self.thread_key


class InboundEmail(BaseModel):
    """E-mail entrant conservé tel quel, avec son statut de traitement."""

    STATUS_RECEIVED = 'RECEIVED'
    STATUS_IGNORED = 'IGNORED'
    STATUS_DRAFT = 'DRAFT'
    STATUS_REPLIED = 'REPLIED'
    STATUS_ERROR = 'ERROR'
    STATUS_CHOICES = [
        (STATUS_RECEIVED, 'Reçu'),
        (STATUS_IGNORED, 'Ignoré'),
        (STATUS_DRAFT, 'Brouillon en attente'),
        (STATUS_REPLIED, 'Répondu'),
        (STATUS_ERROR, 'Erreur'),
    ]

    message_id = models.CharField(
        max_length=512, unique=True,
        help_text="Message-ID normalisé, ou empreinte de repli si absent.",
    )
    sender_email = models.EmailField(db_index=True)
    sender_name = models.CharField(max_length=255, blank=True)
    subject = models.CharField(max_length=1000, blank=True)
    body_text = models.TextField(blank=True)
    body_html = models.TextField(blank=True)
    headers = models.JSONField(default=dict, blank=True)
    received_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_RECEIVED)
    ignore_reason = models.CharField(max_length=255, blank=True)
    raw_size = models.PositiveIntegerField(default=0)

    thread = models.ForeignKey(
        EmailThread, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='inbound_emails',
    )
    expert = models.ForeignKey(
        'experts.Expert', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='inbound_emails',
    )

    class Meta:
        verbose_name = "E-mail entrant"
        verbose_name_plural = "E-mails entrants"
        ordering = ['-received_at', '-pk']
        indexes = [
            models.Index(fields=['status', 'received_at']),
            models.Index(fields=['expert', 'received_at']),
        ]

    def __str__(self):
        return f"{self.sender_email} — {self.subject[:60] or '(sans objet)'}"


class EmailReply(BaseModel):
    """Réponse générée (brouillon ou envoyée) à un e-mail entrant."""

    STATUS_DRAFT = 'DRAFT'
    STATUS_APPROVED = 'APPROVED'
    STATUS_SENT = 'SENT'
    STATUS_REJECTED = 'REJECTED'
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Brouillon'),
        (STATUS_APPROVED, 'Approuvé'),
        (STATUS_SENT, 'Envoyé'),
        (STATUS_REJECTED, 'Rejeté'),
    ]

    inbound = models.ForeignKey(
        InboundEmail, on_delete=models.CASCADE, related_name='replies',
    )
    thread = models.ForeignKey(
        EmailThread, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='replies',
    )
    expert = models.ForeignKey(
        'experts.Expert', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='email_replies',
    )
    body = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    category = models.CharField(max_length=40, blank=True)
    confidence = models.FloatField(default=0.0)
    sources = models.JSONField(default=list, blank=True)
    escalated = models.BooleanField(
        default=False,
        help_text="Une prise en charge humaine (WhatsApp/support) a été proposée.",
    )
    send_error = models.CharField(max_length=300, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    sent_message_id = models.CharField(max_length=512, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_email_replies',
    )

    class Meta:
        verbose_name = "Réponse e-mail"
        verbose_name_plural = "Réponses e-mail"
        ordering = ['-created_at', '-pk']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['inbound', 'status']),
        ]

    def __str__(self):
        return f"Réponse #{self.pk} à {self.inbound_id} ({self.get_status_display()})"


class EmailAgentRun(BaseModel):
    """Journal d'un traitement de l'agent (traçabilité et taux de résolution)."""

    OUTCOME_IGNORED = 'IGNORED'
    OUTCOME_DISABLED = 'DISABLED'
    OUTCOME_DRAFT = 'DRAFT'
    OUTCOME_SENT = 'SENT'
    OUTCOME_ERROR = 'ERROR'
    OUTCOME_CHOICES = [
        (OUTCOME_IGNORED, 'Ignoré'),
        (OUTCOME_DISABLED, 'Agent désactivé'),
        (OUTCOME_DRAFT, 'Brouillon'),
        (OUTCOME_SENT, 'Envoyé'),
        (OUTCOME_ERROR, 'Erreur'),
    ]

    inbound = models.ForeignKey(
        InboundEmail, on_delete=models.CASCADE, related_name='agent_runs',
    )
    expert = models.ForeignKey(
        'experts.Expert', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='email_agent_runs',
    )
    mode = models.CharField(max_length=10, blank=True)
    category = models.CharField(max_length=40, blank=True)
    confidence = models.FloatField(default=0.0)
    sources = models.JSONField(default=list, blank=True)
    escalated = models.BooleanField(default=False)
    outcome = models.CharField(max_length=12, choices=OUTCOME_CHOICES, default=OUTCOME_ERROR)
    error = models.TextField(blank=True)

    class Meta:
        verbose_name = "Journal agent e-mail"
        verbose_name_plural = "Journal agent e-mail"
        ordering = ['-created_at', '-pk']
        indexes = [
            models.Index(fields=['outcome', 'created_at']),
        ]

    def __str__(self):
        return f"Traitement #{self.pk} — {self.get_outcome_display()}"
