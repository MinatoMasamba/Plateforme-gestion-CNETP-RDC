from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException
from rest_framework.permissions import AllowAny, IsAuthenticated, BasePermission
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.norms.models import Norme
from apps.public.models import PublicAmendement
from .serializers import (
    PublicAmendementSerializer,
    PublicAmendementDetailSerializer,
    PublicAmendementInternalSerializer,
    PublicAmendementReviewSerializer,
    validate_inquiry_norme,
)


class CanReviewPublicInquiry(BasePermission):
    """La coordination réelle est requise, le drapeau CTC seul ne suffit pas."""

    def has_permission(self, request, view):
        from django.core.exceptions import PermissionDenied
        from apps.governance.ctc_workflow import coordinator_context

        if not request.user or not request.user.is_authenticated:
            return False
        expert = getattr(request.user, 'expert_profile', None)
        try:
            coordinator_context(expert)
        except PermissionDenied:
            return False
        return True


class InquiryConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'Une décision existe déjà ; une reprise explicite est nécessaire.'


class PublicAmendementViewSet(viewsets.ModelViewSet):
    """Dépôt public et décision interne protégée."""

    queryset = PublicAmendement.objects.all()
    serializer_class = PublicAmendementSerializer
    http_method_names = ['get', 'post', 'head', 'options']

    def get_permissions(self):
        if self.action in ('create', 'submit_for_norm'):
            return [AllowAny()]
        return [IsAuthenticated(), CanReviewPublicInquiry()]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PublicAmendementDetailSerializer
        if self.action == 'review':
            return PublicAmendementReviewSerializer
        if self.action == 'pending_review':
            return PublicAmendementInternalSerializer
        return PublicAmendementSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        norme_id = self.request.query_params.get('norme_id')
        if norme_id:
            queryset = queryset.filter(norme_id=norme_id)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset.order_by('-created_at')

    @transaction.atomic
    def perform_create(self, serializer):
        norme = Norme.objects.select_for_update().get(
            pk=serializer.validated_data['norme'].pk,
        )
        validate_inquiry_norme(norme)
        serializer.save(norme=norme)

    @action(detail=False, methods=['post'])
    def submit_for_norm(self, request):
        payload = request.data.copy()
        norme_id = payload.get('norme_id') or payload.get('norme')
        if (
            payload.get('norme')
            and payload.get('norme_id')
            and str(payload['norme']) != str(payload['norme_id'])
        ):
            return Response(
                {'detail': 'Les références de norme doivent correspondre.'},
                status=400,
            )
        payload['norme'] = norme_id
        serializer = self.get_serializer(data=payload)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def review(self, request, pk=None):
        from apps.governance.models import PlatformFreeze

        if PlatformFreeze.get_solo().is_locked:
            return Response(
                {'detail': 'Plateforme verrouillée : décision suspendue.'},
                status=423,
            )
        amendment = self.get_queryset().select_for_update().get(
            pk=self.get_object().pk,
        )
        serializer = self.get_serializer(
            amendment,
            data=request.data,
            partial=True,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        if amendment.status in ('ACCEPTED', 'REJECTED', 'ARCHIVED'):
            raise InquiryConflict()
        before = {
            'status': amendment.status,
            'review_notes': amendment.review_notes,
            'reviewed_by': amendment.reviewed_by,
        }
        serializer.save()
        AuditLog.objects.create(
            user=request.user,
            action='UPDATE',
            content_type='public.PublicAmendement',
            object_id=amendment.pk,
            object_repr=f'Contribution publique {amendment.pk}',
            changes={
                'scope': 'ctc',
                'action': 'public_amendment_review',
                'before': before,
                'after': {
                    'status': amendment.status,
                    'review_notes': amendment.review_notes,
                    'reviewed_by': amendment.reviewed_by,
                },
            },
        )
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_norm(self, request):
        if not request.query_params.get('norme_id'):
            return Response(
                {'error': 'Le paramètre norme_id est requis.'},
                status=400,
            )
        return Response(
            self.get_serializer(self.get_queryset(), many=True).data,
        )

    @action(detail=False, methods=['get'])
    def pending_review(self, request):
        amendments = self.get_queryset().filter(
            status__in=['PENDING', 'UNDER_REVIEW'],
        ).order_by('created_at')
        return Response(
            PublicAmendementInternalSerializer(amendments, many=True).data,
        )

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        amendments = self.get_queryset()
        return Response({
            'total': amendments.count(),
            'pending': amendments.filter(status='PENDING').count(),
            'under_review': amendments.filter(status='UNDER_REVIEW').count(),
            'accepted': amendments.filter(status='ACCEPTED').count(),
            'rejected': amendments.filter(status='REJECTED').count(),
            'archived': amendments.filter(status='ARCHIVED').count(),
        })
