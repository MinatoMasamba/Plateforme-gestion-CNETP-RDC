from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel, User
from apps.experts.models import Expert


class ExpertAssignmentChange(BaseModel):
    """Demande et historique figé d'un transfert LEGACY ou Phoenix."""

    class Circuit(models.TextChoices):
        LEGACY = 'LEGACY', 'CTM / WG (LEGACY)'
        PHOENIX = 'PHOENIX', 'SC / GT (Phoenix)'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        APPROVED = 'APPROVED', 'Approuvée'
        REJECTED = 'REJECTED', 'Rejetée'

    circuit = models.CharField(max_length=10, choices=Circuit.choices)
    expert = models.ForeignKey(
        Expert, on_delete=models.PROTECT, related_name='assignment_changes',
    )
    requester = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name='assignment_change_requests',
    )
    reason = models.TextField()
    evidence_reference = models.CharField(max_length=500, blank=True)

    effective_from = models.DateField()

    legacy_ctm = models.ForeignKey(
        'governance.CTM', on_delete=models.PROTECT, null=True, blank=True,
        related_name='assignment_change_targets',
    )
    legacy_wg = models.ForeignKey(
        'governance.WG', on_delete=models.PROTECT, null=True, blank=True,
        related_name='assignment_change_targets',
    )
    phoenix_version = models.ForeignKey(
        'governance.OrganisationVersion', on_delete=models.PROTECT,
        null=True, blank=True, related_name='assignment_changes',
    )
    phoenix_sc = models.ForeignKey(
        'governance.Organe', on_delete=models.PROTECT, null=True, blank=True,
        related_name='assignment_change_targets',
    )
    phoenix_gt = models.ForeignKey(
        'governance.GroupeCible', on_delete=models.PROTECT, null=True, blank=True,
        related_name='assignment_change_targets',
    )

    old_ctm = models.ForeignKey(
        'governance.CTM', on_delete=models.PROTECT, null=True, blank=True,
        related_name='+',
    )
    old_wg = models.ForeignKey(
        'governance.WG', on_delete=models.PROTECT, null=True, blank=True,
        related_name='+',
    )
    old_sc = models.ForeignKey(
        'governance.Organe', on_delete=models.PROTECT, null=True, blank=True,
        related_name='+',
    )
    old_gt = models.ForeignKey(
        'governance.GroupeCible', on_delete=models.PROTECT, null=True, blank=True,
        related_name='+',
    )
    old_effective_to = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    decision_actor = models.ForeignKey(
        User, on_delete=models.PROTECT, null=True, blank=True, related_name='+',
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_reason = models.TextField(blank=True)
    decision_reference = models.CharField(max_length=250, blank=True)
    application = models.JSONField(default=dict, blank=True)
    works = models.ManyToManyField(
        'norms.Norme', blank=True, related_name='assignment_changes',
    )

    class Meta:
        ordering = ['-created_at', '-id']
        indexes = [
            models.Index(fields=['expert', 'circuit', 'status']),
            models.Index(fields=['circuit', 'status']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['expert', 'circuit'], condition=models.Q(status='PENDING'),
                name='one_pending_assignment_change',
            ),
        ]
        permissions = [
            ('approve_legacy_assignment', 'Approuver une affectation LEGACY'),
            ('approve_phoenix_assignment', 'Approuver une affectation Phoenix'),
        ]

    def clean(self):
        if not self.requester_id:
            raise ValidationError('Le demandeur est requis.')
        if self.circuit == self.Circuit.LEGACY:
            if not self.legacy_ctm_id or self.phoenix_version_id or self.phoenix_sc_id or self.phoenix_gt_id:
                raise ValidationError('Une demande LEGACY vise exclusivement un CTM/WG.')
            if self.legacy_wg_id and self.legacy_wg.ctm_id != self.legacy_ctm_id:
                raise ValidationError('Le WG doit appartenir au CTM cible.')
        elif self.circuit == self.Circuit.PHOENIX:
            if (
                not self.phoenix_version_id or not self.phoenix_sc_id
                or self.legacy_ctm_id or self.legacy_wg_id
            ):
                raise ValidationError('Une demande Phoenix vise exclusivement une version et une SC/GT.')
            if self.phoenix_sc.version_id != self.phoenix_version_id:
                raise ValidationError('La SC doit appartenir à la version Phoenix cible.')
            if self.phoenix_gt_id and self.phoenix_gt.sc_id != self.phoenix_sc_id:
                raise ValidationError('Le GT doit appartenir à la SC cible.')
        if self.status in (self.Status.APPROVED, self.Status.REJECTED):
            if not self.decision_actor_id or not self.decided_at:
                raise ValidationError('Une décision exige un acteur et une date.')
            if self.decision_actor_id == self.requester_id:
                raise ValidationError("Le demandeur ne peut pas approuver ou rejeter sa propre demande.")
        if self.status == self.Status.APPROVED and not self.decision_reference.strip():
            raise ValidationError("Une approbation exige une référence de décision.")

    def __str__(self):
        return f'{self.expert} — {self.get_circuit_display()} ({self.status})'
