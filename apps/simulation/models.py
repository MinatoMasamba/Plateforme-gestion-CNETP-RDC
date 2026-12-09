"""Modèles de l'app de simulation et d'entraînement des experts.

Les données de simulation sont volontairement isolées du reste de la
plateforme : un scénario, une session et les actions des participants ne
modifient ni les normes, ni les documents, ni la gouvernance réelle.
"""

from django.conf import settings
from django.db import models

from apps.core.models import BaseModel

User = settings.AUTH_USER_MODEL


class SimulationScenario(BaseModel):
    """Scénario pédagogique d'entraînement (solo ou en équipe)."""

    class Difficulty(models.TextChoices):
        INITIATION = 'INITIATION', 'Initiation'
        INTERMEDIAIRE = 'INTERMEDIAIRE', 'Intermédiaire'
        AVANCE = 'AVANCE', 'Avancé'

    code = models.SlugField(max_length=40, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    difficulty = models.CharField(
        max_length=20,
        choices=Difficulty.choices,
        default=Difficulty.INITIATION,
    )
    max_team_size = models.PositiveSmallIntegerField(default=4)
    steps = models.JSONField(
        default=list,
        blank=True,
        help_text="Liste d'étapes : [{'title': ..., 'instruction': ...}, ...]",
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'title']
        verbose_name = 'Scénario de simulation'
        verbose_name_plural = 'Scénarios de simulation'

    def __str__(self):
        return f'{self.code} — {self.title}'

    @property
    def step_count(self):
        return len(self.steps or [])


class SimulationSession(BaseModel):
    """Une partie d'entraînement, individuelle ou en équipe."""

    class Mode(models.TextChoices):
        SOLO = 'SOLO', 'Individuel'
        TEAM = 'TEAM', 'En équipe'

    class Status(models.TextChoices):
        LOBBY = 'LOBBY', "Salle d'attente"
        RUNNING = 'RUNNING', 'En cours'
        COMPLETED = 'COMPLETED', 'Terminée'
        ABANDONED = 'ABANDONED', 'Abandonnée'

    scenario = models.ForeignKey(
        SimulationScenario,
        on_delete=models.CASCADE,
        related_name='sessions',
    )
    mode = models.CharField(max_length=10, choices=Mode.choices, default=Mode.SOLO)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.LOBBY,
    )
    join_code = models.CharField(max_length=8, blank=True, default='', db_index=True)
    facilitator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='facilitated_simulations',
    )
    current_step = models.PositiveSmallIntegerField(default=0)
    context = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Session de simulation'
        verbose_name_plural = 'Sessions de simulation'

    def __str__(self):
        return f'{self.scenario.code} — {self.get_mode_display()} #{self.pk}'

    @property
    def step_count(self):
        return self.scenario.step_count

    @property
    def progress_percent(self):
        if not self.step_count:
            return 100 if self.status == self.Status.COMPLETED else 0
        return min(100, int(self.current_step * 100 / self.step_count))

    @property
    def current_step_definition(self):
        if self.current_step < self.step_count:
            return self.scenario.steps[self.current_step]
        return None

    @property
    def score(self):
        return int((self.context or {}).get('score', 0))

    @property
    def max_score(self):
        return sum(int(step.get('points', 1)) for step in (self.scenario.steps or []) if step.get('choices'))

    @property
    def score_percent(self):
        if not self.max_score:
            return None
        return int(self.score * 100 / self.max_score)

    @property
    def last_feedback(self):
        answers = (self.context or {}).get('answers', {})
        if not answers:
            return None
        return answers[str(max(int(key) for key in answers))]

    def is_member(self, user):
        if not getattr(user, 'is_authenticated', False):
            return False
        return self.participants.filter(user=user).exists()

    def is_facilitator(self, user):
        if not getattr(user, 'is_authenticated', False):
            return False
        return (
            self.facilitator_id == user.id
            or self.participants.filter(user=user, role=SimulationParticipant.Role.FACILITATOR).exists()
        )


class SimulationParticipant(BaseModel):
    """Participant rattaché à une session."""

    class Role(models.TextChoices):
        FACILITATOR = 'FACILITATEUR', 'Facilitateur'
        MEMBER = 'MEMBRE', 'Membre'
        OBSERVER = 'OBSERVATEUR', 'Observateur'

    session = models.ForeignKey(
        SimulationSession,
        on_delete=models.CASCADE,
        related_name='participants',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='simulation_participations',
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
    )
    display_name = models.CharField(max_length=120, blank=True)

    class Meta:
        unique_together = ('session', 'user')
        ordering = ['created_at']
        verbose_name = 'Participant de simulation'
        verbose_name_plural = 'Participants de simulation'

    def __str__(self):
        return self.display_name or getattr(self.user, 'get_full_name', lambda: '')() or str(self.user)


class SimulationAction(BaseModel):
    """Trace horodatée des actions d'une session (historique pédagogique)."""

    session = models.ForeignKey(
        SimulationSession,
        on_delete=models.CASCADE,
        related_name='actions',
    )
    participant = models.ForeignKey(
        SimulationParticipant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='actions',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='simulation_actions',
    )
    step_index = models.PositiveSmallIntegerField(default=0)
    action = models.CharField(max_length=30, default='SUBMIT')
    content = models.TextField(blank=True)
    payload = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Action de simulation'
        verbose_name_plural = 'Actions de simulation'

    def __str__(self):
        return f'{self.action} — {self.session_id} (étape {self.step_index})'
