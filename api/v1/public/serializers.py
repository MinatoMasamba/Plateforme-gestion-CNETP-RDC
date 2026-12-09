from rest_framework import serializers
from apps.public.models import PublicAmendement
from django.utils import timezone


def validate_inquiry_norme(norme):
    """Le dépôt v1 ne remplace pas une enquête Phoenix et ses habilitations."""
    if norme.circuit_version != 'LEGACY':
        raise serializers.ValidationError({'norme': 'Utiliser le circuit Phoenix pour cette enquête.'})
    if norme.status != 'PUBLIC_INQUIRY':
        raise serializers.ValidationError({'norme': 'Cette norme n’est pas en phase d’enquête publique.'})
    today = timezone.localdate()
    if norme.public_inquiry_start and today < norme.public_inquiry_start:
        raise serializers.ValidationError({'norme': 'L’enquête publique n’est pas encore ouverte.'})
    if norme.public_inquiry_end and today > norme.public_inquiry_end:
        raise serializers.ValidationError({'norme': 'La période d’enquête publique est terminée.'})
    return norme


class PublicAmendementSerializer(serializers.ModelSerializer):
    """Serializer pour PublicAmendement (créer/lister)"""
    status_display = serializers.CharField(source='get_status_display_fr', read_only=True)

    class Meta:
        model = PublicAmendement
        fields = [
            'id', 'norme', 'title', 'description',
            'justification', 'status', 'status_display',
            'proposed_by_name', 'proposed_by_email', 'proposed_by_organization',
            'proposed_by_province',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'status', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'proposed_by_name': {'write_only': True},
            'proposed_by_email': {'write_only': True},
            'proposed_by_organization': {'write_only': True},
            'proposed_by_province': {'write_only': True},
        }

    def validate_norme(self, value):
        return validate_inquiry_norme(value)

    def create(self, validated_data):
        """Créer un nouvel amendement public"""
        amendment = PublicAmendement.objects.create(**validated_data)
        return amendment


class PublicAmendementDetailSerializer(serializers.ModelSerializer):
    """Serializer détaillé pour PublicAmendement"""
    status_display = serializers.CharField(source='get_status_display_fr', read_only=True)
    norme_title = serializers.CharField(source='norme.title', read_only=True)
    norme_reference = serializers.CharField(source='norme.reference_number', read_only=True)

    class Meta:
        model = PublicAmendement
        fields = [
            'id', 'norme', 'norme_title', 'norme_reference',
            'title', 'description', 'justification',
            'status', 'status_display',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'status', 'created_at', 'updated_at',
            'norme_title', 'norme_reference',
        ]


class PublicAmendementInternalSerializer(serializers.ModelSerializer):
    """Vue réservée au secrétariat chargé de l'instruction."""

    status_display = serializers.CharField(source='get_status_display_fr', read_only=True)

    class Meta:
        model = PublicAmendement
        fields = [
            'id', 'norme', 'proposed_by_name', 'proposed_by_email',
            'proposed_by_organization', 'title', 'description', 'justification',
            'status', 'status_display', 'review_notes', 'reviewed_by',
            'reviewed_at', 'created_at', 'updated_at',
        ]
        read_only_fields = fields


class PublicAmendementReviewSerializer(serializers.ModelSerializer):
    """Serializer pour révision par CTC"""
    class Meta:
        model = PublicAmendement
        fields = ['status', 'review_notes', 'reviewed_by']
        read_only_fields = ['reviewed_by']

    def validate(self, attrs):
        decision = attrs.get('status')
        if decision not in ('UNDER_REVIEW', 'ACCEPTED', 'REJECTED', 'ARCHIVED'):
            raise serializers.ValidationError({'status': 'Une décision de révision valide est obligatoire.'})
        if decision in ('ACCEPTED', 'REJECTED', 'ARCHIVED') and not attrs.get('review_notes', '').strip():
            raise serializers.ValidationError({'review_notes': 'Une décision finale doit être motivée.'})
        return attrs

    def update(self, instance, validated_data):
        """Mettre à jour le statut de révision"""
        instance.mark_as_reviewed(
            reviewer_name=self.context['request'].user.get_full_name() or self.context['request'].user.username,
            notes=validated_data.get('review_notes', instance.review_notes),
            status=validated_data.get('status', instance.status)
        )
        return instance
