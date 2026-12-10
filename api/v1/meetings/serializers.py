from rest_framework import serializers
from apps.meetings.services.joining import availability_for_user
from apps.meetings.models import (
    Reunion, Presence, ProcessusVerbaux, ReunionVote, ReunionParticipant, PresenceSession,
)
from ..experts.serializers import ExpertBasicSerializer


class ReunionParticipantSerializer(serializers.ModelSerializer):
    """Invité d'une réunion, avec ses droits de salle."""

    expert_name = serializers.CharField(source='expert.user.get_full_name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = ReunionParticipant
        fields = [
            'id', 'reunion', 'expert', 'expert_name', 'role', 'role_display',
            'peut_parler', 'peut_video', 'invite_le', 'exclu_jusqua',
        ]
        read_only_fields = ['id', 'expert_name', 'role_display', 'invite_le']


class ReunionParticipantWriteSerializer(serializers.ModelSerializer):
    """Création/mise à jour d'un invité par un gestionnaire."""

    class Meta:
        model = ReunionParticipant
        fields = ['expert', 'role', 'peut_parler', 'peut_video', 'exclu_jusqua']

    def validate_expert(self, value):
        if value.status != 'ACTIVE' or not value.user.is_active:
            raise serializers.ValidationError('Choisissez un expert dont le compte est actif.')
        return value


class PresenceSessionSerializer(serializers.ModelSerializer):
    """Session de connexion à la salle."""

    expert_name = serializers.CharField(source='expert.user.get_full_name', read_only=True)

    class Meta:
        model = PresenceSession
        fields = [
            'id', 'reunion', 'expert', 'expert_name', 'livekit_sid',
            'joined_at', 'left_at', 'left_reason',
        ]
        read_only_fields = ['id', 'expert_name']


class PresenceSerializer(serializers.ModelSerializer):
    """Serializer pour les présences"""
    expert_name = serializers.CharField(source='expert.user.get_full_name', read_only=True)
    expert_structure = serializers.CharField(source='expert.structure.name', read_only=True)

    class Meta:
        model = Presence
        fields = [
            'id', 'reunion', 'expert', 'expert_name', 'expert_structure', 'status',
            'marked_at', 'marked_by'
        ]
        read_only_fields = ['id', 'expert_name', 'expert_structure', 'marked_at']


class ReunionVoteSerializer(serializers.ModelSerializer):
    """Serializer pour les votes électroniques de réunion."""
    expert_name = serializers.CharField(source='expert.user.get_full_name', read_only=True)

    class Meta:
        model = ReunionVote
        fields = ['id', 'reunion', 'expert', 'expert_name', 'choix', 'justification', 'voted_at'
        ]
        read_only_fields = ['id', 'expert', 'expert_name', 'voted_at']


class ProcessusVerbauxSerializer(serializers.ModelSerializer):
    """Serializer pour les procès-verbaux"""
    reunion_info = serializers.SerializerMethodField()

    class Meta:
        model = ProcessusVerbaux
        fields = [
            'id', 'reunion', 'reunion_info', 'titre', 'contenu',
            'nombre_presents', 'nombre_absents', 'quorum_atteint',
            'redaction', 'points_discutes', 'decisions', 'actions', 'valide_par',
            'generated_at', 'signed_by', 'signature_date', 'revision'
        ]
        read_only_fields = ['id', 'generated_at']

    def get_reunion_info(self, obj):
        """Récupérer les infos de réunion"""
        return {
            'id': obj.reunion.id,
            'type': obj.reunion.type,
            'date': obj.reunion.date,
            'titre': obj.reunion.titre
        }


class MeetingJoinAvailabilityMixin:
    def get_join_availability(self, obj):
        request = self.context.get('request')
        return availability_for_user(obj, request.user if request else None)


class ReunionBasicSerializer(MeetingJoinAvailabilityMixin, serializers.ModelSerializer):
    """Serializer basique pour les réunions"""
    join_availability = serializers.SerializerMethodField()
    presences_count = serializers.SerializerMethodField()
    ctm_name = serializers.CharField(source='ctm.name', read_only=True)
    wg_name = serializers.CharField(source='wg.name', read_only=True)
    norme_reference = serializers.CharField(source='norme.reference_number', read_only=True)

    class Meta:
        model = Reunion
        fields = [
            'id', 'type', 'titre', 'description', 'ctm', 'ctm_name', 'wg', 'wg_name',
            'norme', 'norme_reference',
            'document_reglementaire', 'date', 'lieu', 'lien_reunion_virtuelle',
            'mode', 'room_name', 'ouverture_salle', 'cloture_salle',
            'enregistrement_actif', 'consentement_enregistrement',
            'ordre_jour', 'status', 'presences_count', 'created_at', 'join_availability'
        ]
        read_only_fields = ['id', 'created_at']

    def get_presences_count(self, obj):
        return obj.presences.count()


class ReunionDetailSerializer(MeetingJoinAvailabilityMixin, serializers.ModelSerializer):
    """Serializer détaillé pour les réunions"""
    presences = PresenceSerializer(many=True, read_only=True)
    participants = ReunionParticipantSerializer(many=True, read_only=True)
    votes = ReunionVoteSerializer(many=True, read_only=True)
    pv = ProcessusVerbauxSerializer(read_only=True)
    capabilities = serializers.SerializerMethodField()
    join_availability = serializers.SerializerMethodField()

    def get_capabilities(self, obj):
        from datetime import timedelta
        from django.utils import timezone
        from ..permissions import IsReunionManager, IsCTCCoordinator
        request = self.context.get('request')
        invited = bool(request and obj.participants.filter(expert__user=request.user).exists())
        active = obj.status in ('PLANNED', 'IN_PROGRESS')
        can_join = self.get_join_availability(obj)['can_join']
        return {
            'can_manage': bool(request and IsReunionManager().has_object_permission(request, None, obj)),
            'can_validate_pv': bool(request and IsCTCCoordinator().has_permission(request, None)),
            'can_participate': invited,
            'can_join': can_join,
            'can_checkin': invited and active and timezone.now() >= obj.date - timedelta(minutes=15),
            'can_vote': bool(request and invited and active and obj.presences.filter(expert__user=request.user, status='PRESENT').exists()),
        }
    ctm_name = serializers.CharField(source='ctm.name', read_only=True)
    wg_name = serializers.CharField(source='wg.name', read_only=True)
    norme_reference = serializers.CharField(source='norme.reference_number', read_only=True)
    organisateur_name = serializers.CharField(
        source='organisateur.user.get_full_name',
        read_only=True
    )

    class Meta:
        model = Reunion
        fields = [
            'id', 'type', 'titre', 'description', 'ctm', 'ctm_name', 'wg', 'wg_name',
            'norme', 'norme_reference',
            'document_reglementaire', 'date', 'lieu',
            'lien_reunion_virtuelle', 'mode', 'room_name', 'ouverture_salle',
            'cloture_salle', 'enregistrement_actif', 'consentement_enregistrement',
            'ordre_jour', 'status',
            'organisateur', 'organisateur_name', 'presences', 'participants',
            'votes', 'pv', 'created_at', 'updated_at', 'document_links',
            'question_vote', 'preparation_revision', 'capabilities', 'join_availability'
        ]
        read_only_fields = [
            'id', 'organisateur_name', 'presences', 'participants', 'votes', 'pv',
            'created_at', 'updated_at'
        ]


class ReunionCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour créer/mettre à jour une réunion"""
    commencer_maintenant = serializers.BooleanField(write_only=True, required=False, default=False)

    class Meta:
        model = Reunion
        fields = [
            'type', 'titre', 'description', 'ctm', 'wg', 'norme', 'document_reglementaire', 'date', 'lieu',
            'lien_reunion_virtuelle', 'mode', 'enregistrement_actif', 'consentement_enregistrement',
            'ordre_jour', 'commencer_maintenant', 'document_links', 'cloture_salle',
        ]
        extra_kwargs = {'date': {'required': False}}

    def validate_document_links(self, value):
        from urllib.parse import urlsplit

        if not isinstance(value, list) or len(value) > 50:
            raise serializers.ValidationError('Ajoutez au maximum 50 documents.')
        clean = []
        for row in value:
            title = str((row or {}).get('title', '')).strip()
            url = str((row or {}).get('url', '')).strip()
            parts = urlsplit(url)
            if not title or parts.scheme != 'https' or not parts.netloc:
                raise serializers.ValidationError('Chaque document exige un titre et un lien HTTPS valide.')
            clean.append({'title': title[:255], 'url': url[:2000]})
        return clean

    def validate(self, attrs):
        """L'instant de départ immédiat est fixé côté serveur, pas par le navigateur."""
        from django.utils import timezone
        immediate = attrs.pop('commencer_maintenant', False)
        if immediate:
            if self.instance is not None:
                raise serializers.ValidationError({'commencer_maintenant': 'Cette option est réservée à la création.'})
            if attrs.get('mode', 'PRESENTIEL') != 'SALLE':
                raise serializers.ValidationError({'mode': 'Choisissez une salle de la plateforme pour créer et rejoindre maintenant.'})
            attrs['date'] = timezone.now()
        elif 'date' not in attrs and self.instance is None:
            raise serializers.ValidationError({'date': 'Indiquez la date et l’heure de la réunion.'})
        elif 'date' in attrs and attrs['date'] < timezone.now():
            raise serializers.ValidationError({'date': 'La date de la réunion ne peut pas être dans le passé.'})

        meeting_mode = attrs.get('mode', getattr(self.instance, 'mode', None))
        start_at = attrs.get('date', getattr(self.instance, 'date', None))
        close_at = attrs.get('cloture_salle', getattr(self.instance, 'cloture_salle', None))

        if meeting_mode != 'SALLE':
            attrs['cloture_salle'] = None
        elif close_at:
            if start_at and close_at <= start_at:
                raise serializers.ValidationError({'cloture_salle': 'La fermeture de salle doit être postérieure au début de la réunion.'})
            if close_at <= timezone.now():
                raise serializers.ValidationError({'cloture_salle': 'La fermeture de salle doit être dans le futur.'})

        meeting_type = attrs.get('type', getattr(self.instance, 'type', None))
        group = attrs.get('wg', getattr(self.instance, 'wg', None))
        ctm = attrs.get('ctm', getattr(self.instance, 'ctm', None))
        if meeting_type == 'WG' and group is None:
            raise serializers.ValidationError({'wg': 'Choisissez le groupe de travail concerné.'})
        if meeting_type == 'CTM' and ctm is None:
            raise serializers.ValidationError({'ctm': 'Choisissez le comité technique miroir concerné.'})
        if group is not None and ctm is not None and group.ctm_id != ctm.pk:
            raise serializers.ValidationError({'wg': 'Le groupe doit appartenir au comité choisi.'})
        if meeting_mode == 'EXTERNE' and not attrs.get('lien_reunion_virtuelle', getattr(self.instance, 'lien_reunion_virtuelle', None)):
            raise serializers.ValidationError({'lien_reunion_virtuelle': 'Indiquez le lien de visioconférence externe.'})
        norme = attrs.get('norme', getattr(self.instance, 'norme', None))
        if norme:
            expected_ctm_id = norme.ctm_id
            expected_wg_id = norme.wg_id
            actual_ctm_id = ctm.pk if ctm else (group.ctm_id if group else None)
            actual_wg_id = group.pk if group else None
            if (
                expected_ctm_id != actual_ctm_id
                or expected_wg_id and expected_wg_id != actual_wg_id
            ):
                raise serializers.ValidationError({
                    'norme': (
                        "La norme doit appartenir à la même sous-commission "
                        "et au même groupe que la réunion."
                    ),
                })
        return attrs


class ReunionStatusUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour le statut d'une réunion"""
    class Meta:
        model = Reunion
        fields = ['status']

    def validate_status(self, value):
        """Vérifier les transitions de statut valides"""
        instance = self.instance
        if instance:
            valid_transitions = {
                'PLANNED': ['IN_PROGRESS', 'CANCELLED'],
                'IN_PROGRESS': ['COMPLETED', 'CANCELLED'],
                'COMPLETED': ['IN_PROGRESS'],
                'CANCELLED': [],
            }

            allowed_statuses = valid_transitions.get(instance.status, [])
            if value not in allowed_statuses:
                raise serializers.ValidationError(
                    f"Transition invalide de {instance.status} à {value}."
                )
        return value


class PresenceCheckInSerializer(serializers.ModelSerializer):
    """Serializer pour enregistrer la présence"""
    class Meta:
        model = Presence
        fields = ['status']


class ReunionSummarySerializer(serializers.Serializer):
    """Résumé d'une réunion"""
    reunion_id = serializers.IntegerField()
    titre = serializers.CharField()
    date = serializers.DateTimeField()
    total_experts = serializers.IntegerField()
    presents = serializers.IntegerField()
    absents = serializers.IntegerField()
    quorum_percentage = serializers.DecimalField(max_digits=5, decimal_places=2)


class ReunionStatsSerializer(serializers.Serializer):
    """Statistiques sur les réunions"""
    total_reunions = serializers.IntegerField()
    by_type = serializers.DictField(child=serializers.IntegerField())
    average_attendance = serializers.DecimalField(max_digits=5, decimal_places=2)
    total_pv_generated = serializers.IntegerField()
