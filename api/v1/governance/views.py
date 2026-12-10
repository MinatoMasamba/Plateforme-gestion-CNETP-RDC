from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.core.exceptions import (
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)

from apps.governance.models import CTM, WG, Affectation, ComitePilotage, PilotageMembreship
from apps.experts.models import Expert
from .serializers import (
    CTMBasicSerializer, CTMDetailSerializer, CTMCreateUpdateSerializer,
    WGBasicSerializer, WGDetailSerializer, WGCreateUpdateSerializer,
    AffectationSerializer, AffectationCreateSerializer, AffectationBulkSerializer,
    ComitePilotageSerializer, RoleCTMSerializer,
    ExpertAssignmentChangeSerializer, ExpertAssignmentChangeRequestSerializer,
    ExpertAssignmentDecisionSerializer,
)
from ..permissions import (
    IsCTCCoordinator, IsExpertOfCTM, IsPilotageMembershipManager,
)
from ..filters import CTMFilter, WGFilter


class CTMViewSet(viewsets.ModelViewSet):
    """ViewSet pour les Comités Techniques (CTM)"""
    queryset = CTM.objects.prefetch_related(
        'working_groups', 'affectations__expert'
    )
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CTMFilter
    search_fields = ['name', 'description', 'iso_reference']
    ordering_fields = ['number', 'name']
    ordering = ['number']

    def get_serializer_class(self):
        """Retourner le serializer approprié"""
        if self.action == 'retrieve':
            return CTMDetailSerializer
        elif self.action == 'list':
            return CTMBasicSerializer
        else:
            return CTMCreateUpdateSerializer

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCTCCoordinator()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def experts(self, request, pk=None):
        """Récupérer tous les experts du CTM"""
        from ..experts.serializers import ExpertListSerializer
        ctm = self.get_object()
        experts = set(
            affectation.expert for affectation in ctm.affectations.all()
        )
        serializer = ExpertListSerializer(experts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def working_groups(self, request, pk=None):
        """Récupérer les groupes de travail du CTM"""
        ctm = self.get_object()
        wgs = ctm.working_groups.all()
        serializer = WGBasicSerializer(wgs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def roles(self, request, pk=None):
        """Récupérer les rôles du CTM"""
        ctm = self.get_object()
        roles = ctm.roles.all()
        serializer = RoleCTMSerializer(roles, many=True)
        return Response(serializer.data)


class WGViewSet(viewsets.ModelViewSet):
    """ViewSet pour les Groupes de Travail (WG)"""
    queryset = WG.objects.select_related('ctm').prefetch_related('affectations__expert')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = WGFilter
    search_fields = ['name', 'description']
    ordering_fields = ['ctm__number', 'number', 'name']
    ordering = ['ctm__number', 'number']

    def get_serializer_class(self):
        """Retourner le serializer approprié"""
        if self.action == 'retrieve':
            return WGDetailSerializer
        elif self.action == 'list':
            return WGDetailSerializer
        else:
            return WGCreateUpdateSerializer

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCTCCoordinator()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def experts(self, request, pk=None):
        """Récupérer tous les experts du WG"""
        from ..experts.serializers import ExpertListSerializer
        wg = self.get_object()
        experts = set(
            affectation.expert for affectation in wg.affectations.all()
        )
        serializer = ExpertListSerializer(experts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def programme(self, request, pk=None):
        """Récupérer les tâches et réunions qui composent le programme du WG."""
        wg = self.get_object()
        tasks = wg.tasks.select_related('assigned_to__user', 'norme').order_by(
            'due_date', '-priority', 'created_at'
        )
        meetings = wg.reunions.order_by('date').filter(
            date__gte=timezone.now(),
            status__in=['PLANNED', 'IN_PROGRESS'],
        )

        return Response({
            'tasks': [{
                'id': task.id,
                'title': task.titre,
                'description': task.description,
                'status': task.status,
                'progress': task.progress,
                'priority': task.priority,
                'due_date': task.due_date,
                'assignee': task.assigned_to.user.get_full_name() if task.assigned_to else '',
                'norme': task.norme.reference_number if task.norme else '',
            } for task in tasks],
            'meetings': [{
                'id': meeting.id,
                'title': meeting.titre,
                'description': meeting.description or '',
                'date': meeting.date,
                'status': meeting.status,
                'location': meeting.lieu or '',
                'mode': meeting.mode,
            } for meeting in meetings],
        })


class AffectationViewSet(viewsets.ModelViewSet):
    """ViewSet pour les affectations (Expert → CTM/WG)"""
    queryset = Affectation.objects.select_related(
        'expert__user', 'expert__structure', 'ctm', 'wg'
    )
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['expert', 'expert__user__username', 'ctm', 'ctm__number', 'wg', 'wg__number']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Retourner le serializer approprié"""
        if self.action == 'create' or self.action == 'update':
            return AffectationCreateSerializer
        elif self.action == 'bulk_create':
            return AffectationBulkSerializer
        return AffectationSerializer

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'bulk_create']:
            return [IsCTCCoordinator()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[IsCTCCoordinator])
    def bulk_create(self, request):
        """Créer plusieurs affectations en une seule requête"""
        serializer = AffectationBulkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        affectations = serializer.save()

        output_serializer = AffectationSerializer(affectations, many=True)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def by_expert(self, request):
        """Récupérer les affectations d'un expert"""
        expert_id = request.query_params.get('expert_id')
        if not expert_id:
            return Response(
                {'detail': 'expert_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        affectations = self.get_queryset().filter(expert_id=expert_id)
        serializer = AffectationSerializer(affectations, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_ctm(self, request):
        """Récupérer les affectations d'un CTM"""
        ctm_id = request.query_params.get('ctm_id')
        if not ctm_id:
            return Response(
                {'detail': 'ctm_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        affectations = self.get_queryset().filter(ctm_id=ctm_id)
        serializer = AffectationSerializer(affectations, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_wg(self, request):
        """Récupérer les affectations d'un WG"""
        wg_id = request.query_params.get('wg_id')
        if not wg_id:
            return Response(
                {'detail': 'wg_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        affectations = self.get_queryset().filter(wg_id=wg_id)
        serializer = AffectationSerializer(affectations, many=True)
        return Response(serializer.data)


class ExpertAssignmentChangeViewSet(viewsets.ModelViewSet):
    """Circuit commun de demande et décision d'affectation."""

    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']
    queryset = ExpertAssignmentChangeSerializer.Meta.model.objects.select_related(
        'expert__user', 'requester', 'decision_actor',
        'legacy_ctm', 'legacy_wg', 'phoenix_sc', 'phoenix_gt',
    ).prefetch_related('works')
    serializer_class = ExpertAssignmentChangeSerializer

    def get_queryset(self):
        from apps.governance.assignment_service import can_decide_assignment
        qs = self.queryset
        if self.request.user.is_superuser:
            return qs
        expert = Expert.objects.filter(user=self.request.user).first()
        allowed = ['LEGACY'] if can_decide_assignment(
            self.request.user, 'LEGACY',
        ) else []
        if can_decide_assignment(self.request.user, 'PHOENIX'):
            allowed.append('PHOENIX')
        from django.db.models import Q
        return qs.filter(
            Q(requester=self.request.user)
            | Q(circuit__in=allowed)
            | Q(expert=expert)
        ).distinct()

    def get_serializer_class(self):
        if self.action == 'create':
            return ExpertAssignmentChangeRequestSerializer
        if self.action == 'decide':
            return ExpertAssignmentDecisionSerializer
        return ExpertAssignmentChangeSerializer

    def create(self, request, *args, **kwargs):
        from apps.experts.models import Expert
        from apps.governance.assignment_service import request_assignment_change
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        expert = Expert.objects.filter(user=request.user).first()
        if not expert:
            raise PermissionDenied("Profil expert requis pour demander une affectation.")
        data = dict(serializer.validated_data)
        try:
            change = request_assignment_change(
                expert=expert,
                requester=request.user,
                works=data.pop('works', ()),
                **data,
            )
        except DjangoPermissionDenied as exc:
            raise PermissionDenied(str(exc)) from exc
        except DjangoValidationError as exc:
            raise ValidationError(
                getattr(exc, 'message_dict', None) or exc.messages
            ) from exc
        return Response(
            ExpertAssignmentChangeSerializer(change).data,
            status=status.HTTP_202_ACCEPTED,
        )

    @action(detail=True, methods=['post'])
    def decide(self, request, pk=None):
        from apps.governance.assignment_service import decide_assignment_change
        change = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            change = decide_assignment_change(
                change=change, actor=request.user, **serializer.validated_data,
            )
        except DjangoPermissionDenied as exc:
            raise PermissionDenied(str(exc)) from exc
        except DjangoValidationError as exc:
            raise ValidationError(
                getattr(exc, 'message_dict', None) or exc.messages
            ) from exc
        return Response(ExpertAssignmentChangeSerializer(change).data)

class PilotageMembershipAuditMixin:
    def _audit_membership(self, action, membership, changes):
        from apps.core.models import AuditLog
        AuditLog.objects.create(
            user=self.request.user,
            action=action,
            content_type='governance.PilotageMembreship',
            object_id=membership.pk,
            object_repr=str(membership),
            changes=changes,
        )

    def perform_create(self, serializer):
        membership = serializer.save()
        self._audit_membership('CREATE', membership, {
            'comite': membership.comite_id,
            'expert': membership.expert_id,
            'role': membership.role,
        })

    def perform_update(self, serializer):
        old = {
            'comite': serializer.instance.comite_id,
            'expert': serializer.instance.expert_id,
            'role': serializer.instance.role,
        }
        membership = serializer.save()
        self._audit_membership('UPDATE', membership, {
            'before': old,
            'after': {
                'comite': membership.comite_id,
                'expert': membership.expert_id,
                'role': membership.role,
            },
        })

    def perform_destroy(self, instance):
        snapshot = {
            'comite': instance.comite_id,
            'expert': instance.expert_id,
            'role': instance.role,
        }
        pk = instance.pk
        instance_repr = str(instance)
        instance.delete()
        from apps.core.models import AuditLog
        AuditLog.objects.create(
            user=self.request.user,
            action='DELETE',
            content_type='governance.PilotageMembreship',
            object_id=pk,
            object_repr=instance_repr,
            changes=snapshot,
        )


class RoleCTMViewSet(PilotageMembershipAuditMixin, viewsets.ModelViewSet):
    """ViewSet pour les rôles dans les CTM (PilotageMembreship)"""
    queryset = PilotageMembreship.objects.select_related('comite', 'expert__user')
    permission_classes = [IsAuthenticated]
    serializer_class = RoleCTMSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['comite', 'role', 'expert']
    ordering_fields = ['created_at', 'role']
    ordering = ['-created_at']

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsPilotageMembershipManager()]
        return [IsAuthenticated()]


class ComitePilotageViewSet(PilotageMembershipAuditMixin, viewsets.ModelViewSet):
    """ViewSet pour le comité de pilotage"""
    queryset = PilotageMembreship.objects.select_related(
        'expert__user', 'expert__structure', 'comite'
    )
    permission_classes = [IsAuthenticated]
    serializer_class = ComitePilotageSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['comite__id', 'role', 'expert']
    ordering_fields = ['created_at', 'role']
    ordering = ['-created_at']

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsPilotageMembershipManager()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def active_members(self, request):
        """Récupérer les membres actifs du comité"""
        comite = ComitePilotage.objects.first()
        if not comite:
            return Response([], status=status.HTTP_200_OK)
        members = self.get_queryset().filter(comite=comite)
        serializer = ComitePilotageSerializer(members, many=True)
        return Response(serializer.data)
