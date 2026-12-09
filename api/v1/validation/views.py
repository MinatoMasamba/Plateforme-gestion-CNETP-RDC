from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from datetime import date

from apps.validation.models import LegisticReview
from apps.norms.models import Norme
from apps.governance.models import CTCProcessus, PlatformFreeze
from apps.experts.models import Expert
from .serializers import (
    LegisticReviewBasicSerializer,
    LegisticReviewDetailSerializer,
    LegisticReviewStartSerializer,
    LegisticReviewCompleteSerializer,
    LegisticReviewRejectSerializer
)
from ..permissions import IsLegist, IsCTCCoordinator


def compute_vote_summary(norme):
    """Calcule le décompte de votes (POUR/CONTRE/ABSTENTION) d'une norme."""
    counts = norme.votes.aggregate(
        total=Count('id'),
        for_votes=Count('id', filter=Q(vote='FOR')),
        against_votes=Count('id', filter=Q(vote='AGAINST')),
        abstain_votes=Count('id', filter=Q(vote='ABSTAIN')),
    )
    total = counts['total'] or 0
    for_votes = counts['for_votes'] or 0
    percent_for = round((for_votes / total) * 100, 2) if total else 0
    return {
        'total': total,
        'for': for_votes,
        'against': counts['against_votes'] or 0,
        'abstain': counts['abstain_votes'] or 0,
        'percent_for': percent_for,
        'passes_threshold': total > 0 and percent_for > 50,
    }


def promote_norme_to_ctc_if_vote_passes(norme):
    """
    Marque la norme comme validée par le CTM lorsque le vote atteint la
    majorité qualifiée. Le passage vers la CTC reste ensuite une action
    explicite, conforme au circuit manuel.
    """
    if norme.status not in ('DRAFT', 'INTERNAL_REVIEW'):
        return False
    if not compute_vote_summary(norme)['passes_threshold']:
        return False
    norme.transition_to('CTM_REVIEW')
    norme.ctm_submission_date = date.today()
    norme.is_public = False
    norme.save(update_fields=['ctm_submission_date', 'is_public', 'updated_at'])
    return True


class ReviewConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'Cet examen ne peut plus être modifié dans son état actuel.'


class ReviewLocked(APIException):
    status_code = 423
    default_detail = 'Plateforme verrouillée : écriture suspendue.'


class LegisticReviewViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion du toilettage légistique"""
    queryset = LegisticReview.objects.select_related('norme', 'legist')
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'norme__status']
    search_fields = ['norme__reference_number', 'norme__title', 'legist__user__first_name']
    ordering_fields = ['created_at', 'status', 'review_start_date']
    ordering = ['-created_at']

    WORKFLOW_STEPS = [
        {'id': 1, 'status': 'DRAFT', 'title': 'Conception spécialisée WG'},
        {'id': 2, 'status': 'CTM_REVIEW', 'title': 'Validation Sectorielle CTM'},
        {'id': 3, 'status': 'LEGISTIC_REVIEW', 'title': 'Toilettage CTC'},
        {'id': 4, 'status': 'PUBLIC_INQUIRY', 'title': 'Enquête Publique Numérique'},
        {'id': 5, 'status': 'PILOTAGE_REVIEW', 'title': 'Dépôt Assemblée Plénière'},
        {'id': 6, 'status': 'HOMOLOGATED', 'title': 'Sanction Ministérielle'},
        {'id': 7, 'status': 'PUBLISHED', 'title': 'Publication JO et Portail'},
    ]

    STATUS_TO_STEP = {
        'DRAFT': 1,
        'INTERNAL_REVIEW': 1,
        'CTM_REVIEW': 2,
        'LEGISTIC_REVIEW': 3,
        'PUBLIC_INQUIRY': 4,
        'PILOTAGE_REVIEW': 5,
        'FINAL_REVIEW': 5,
        'ADOPTED': 5,
        'HOMOLOGATED': 6,
        'PUBLISHED': 7,
        'ARCHIVED': 7,
    }

    STEP_TO_STATUS = {
        1: 'DRAFT',
        2: 'CTM_REVIEW',
        3: 'LEGISTIC_REVIEW',
        4: 'PUBLIC_INQUIRY',
        5: 'PILOTAGE_REVIEW',
        6: 'HOMOLOGATED',
        7: 'PUBLISHED',
    }

    def get_serializer_class(self):
        """Retourner le serializer approprié"""
        if self.action == 'retrieve':
            return LegisticReviewDetailSerializer
        elif self.action == 'list':
            return LegisticReviewBasicSerializer
        elif self.action == 'start_review':
            return LegisticReviewStartSerializer
        elif self.action == 'complete_review':
            return LegisticReviewCompleteSerializer
        elif self.action == 'reject_review':
            return LegisticReviewRejectSerializer
        return LegisticReviewBasicSerializer

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ['start_review']:
            return [IsCTCCoordinator()]
        elif self.action in ['complete_review', 'reject_review']:
            return [IsLegist()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCTCCoordinator()]
        return [IsAuthenticated()]

    def _is_ctc_member(self, user):
        return bool(user and user.is_authenticated and (user.is_ctc_staff or user.is_superuser))

    def _jurist(self, user):
        """Le flag CTC ou le statut superuser ne vaut pas mandat de juriste."""
        from apps.governance.phoenix_runtime import active_st_mandate
        from web.ctc_views import get_ctc_context
        if not user or not user.is_authenticated or not user.is_active:
            return None
        expert = Expert.objects.filter(user=user, status='ACTIVE').first()
        context = get_ctc_context(expert) if expert else None
        if not context or context.get('ctc_sub_role') != 'expert_juridique':
            return None
        mandate = active_st_mandate(expert)
        if mandate and mandate.poste.status not in ('VALIDATED', 'ACTIVE'):
            return None
        return expert

    def _coordinator(self, user):
        from apps.governance.phoenix_runtime import active_st_mandate
        from web.ctc_views import get_ctc_context
        expert = Expert.objects.filter(user=user, status='ACTIVE', user__is_active=True).first()
        context = get_ctc_context(expert) if expert else None
        if not context or context.get('ctc_sub_role') not in ('coordonnateur_principal', 'coordonnateur_adjoint'):
            raise PermissionDenied('Action réservée aux coordonnateurs habilités.')
        mandate = active_st_mandate(expert)
        if mandate and mandate.poste.status not in ('VALIDATED', 'ACTIVE'):
            raise PermissionDenied('Le poste de coordination doit être confirmé.')
        return expert

    def _locked_review(self):
        review = self.get_object()
        # Même ordre de verrouillage que les transitions du circuit : processus,
        # puis examen. L'objet est relu après acquisition des verrous.
        CTCProcessus.objects.select_for_update().filter(norme_id=review.norme_id).first()
        return LegisticReview.objects.select_for_update().select_related('norme').get(pk=review.pk)

    def _guard_review(self, request, review, *, ctc_required=False, allow_unassigned=False):
        if PlatformFreeze.get_solo().is_locked:
            raise ReviewLocked()
        if review.norme.circuit_version != 'LEGACY':
            raise ReviewConflict('Utiliser le circuit Phoenix pour ce dossier.')
        expert = Expert.objects.filter(user=request.user, status='ACTIVE', user__is_active=True).first()
        process = CTCProcessus.objects.select_for_update().filter(norme=review.norme).first()
        if ctc_required or process:
            expert = self._jurist(request.user)
            if not expert:
                raise PermissionDenied('Décision réservée au juriste habilité chargé de cet examen.')
            if not process:
                raise ReviewConflict('Le processus CTC doit être initialisé avant cet examen.')
            if process.current_stage != 'MULTI_REVIEW' or process.returned_to_sc_at:
                raise ReviewConflict('Le dossier n’est pas dans la phase des examens parallèles.')
        elif review.norme.status not in ('INTERNAL_REVIEW', 'CTM_REVIEW', 'LEGISTIC_REVIEW'):
            raise ReviewConflict('La phase de la norme ne permet pas cet examen.')
        if not expert or (review.legist_id != expert.pk and not (allow_unassigned and review.legist_id is None)):
            raise PermissionDenied('Cet examen est réservé au légiste qui en a la charge.')
        if review.status not in ('PENDING', 'ASSIGNED', 'IN_REVIEW'):
            raise ReviewConflict()
        return expert, process

    @transaction.atomic
    def perform_create(self, serializer):
        self._coordinator(self.request.user)
        if PlatformFreeze.get_solo().is_locked:
            raise ReviewLocked()
        norme = serializer.validated_data['norme']
        if norme.circuit_version != 'LEGACY':
            raise ReviewConflict('Utiliser le circuit Phoenix pour ce dossier.')
        process = CTCProcessus.objects.select_for_update().filter(norme=norme).first()
        if process and (process.current_stage != 'MULTI_REVIEW' or process.returned_to_sc_at):
            raise ReviewConflict('Le dossier n’est pas dans la phase des examens parallèles.')
        legist = serializer.validated_data.get('legist')
        if legist and (legist.status != 'ACTIVE' or not legist.user.is_active or (process and not self._jurist(legist.user))):
            raise ValidationError({'legist': 'Un légiste actif et habilité est requis.'})
        serializer.save(status='PENDING', approval_date=None, review_end_date=None)

    def _latest_content(self, norme):
        latest = getattr(norme, 'prefetched_latest_version', None) or norme.get_latest_version()
        return latest.content if latest else ''

    def _safe_update_norme_status(self, norme, new_status, update_fields=None):
        norme.transition_to(new_status)
        if update_fields:
            norme.save(update_fields=list(set(update_fields + ['updated_at'])))

    def _vote_summary(self, norme):
        return compute_vote_summary(norme)

    def _ctc_payload(self, norme):
        """Décompose le circuit CTC (5 sous-étapes) pour la norme, si engagée."""
        processus = getattr(norme, 'ctc_processus', None)
        if not processus:
            return None

        stage_order = [key for key, _ in CTCProcessus.STAGE_CHOICES]
        current_idx = stage_order.index(processus.current_stage)
        fully_done = bool(processus.signed_out_at)
        timestamps = {
            'RECEPTION': processus.intake_validated_at or processus.indexed_at or processus.received_at,
            'GEOSPATIAL': processus.sig_completed_at,
            'MULTI_REVIEW': processus.all_reviews_completed_at,
            'INDUSTRIAL': processus.industrial_completed_at,
            'SIGNED_OUT': processus.signed_out_at,
        }
        return {
            'current_stage': processus.current_stage,
            'current_stage_label': processus.get_current_stage_display(),
            'requires_sig': processus.requires_sig,
            'stages': [
                {
                    'key': key,
                    'label': label,
                    'done': idx < current_idx or (fully_done and idx == current_idx),
                    'current': idx == current_idx and not fully_done,
                    'completed_at': timestamps[key].date().isoformat() if timestamps.get(key) else None,
                }
                for idx, (key, label) in enumerate(CTCProcessus.STAGE_CHOICES)
            ],
        }

    def _norme_payload(self, norme):
        vote_summary = self._vote_summary(norme)
        step = self.STATUS_TO_STEP.get(norme.status, 1)
        return {
            'id': norme.id,
            'title': norme.title,
            'code': norme.reference_number,
            'description': norme.description,
            'ctm': getattr(norme.ctm, 'name', ''),
            'ctm_id': norme.ctm_id,
            'wg': getattr(norme.wg, 'name', ''),
            'status': norme.status,
            'status_label': norme.get_status_display(),
            'step': step,
            'workflow_title': self.WORKFLOW_STEPS[step - 1]['title'],
            'updated_at': norme.updated_at.date().isoformat() if norme.updated_at else None,
            'is_public': norme.is_public,
            'votes': vote_summary,
            'download_url': norme.current_version.url if norme.current_version else '',
            'ctc': self._ctc_payload(norme),
        }

    def _review_payload(self, review):
        norme = review.norme
        return {
            **self._norme_payload(norme),
            'review_id': review.id,
            'review_status': review.status,
            'review_status_label': review.get_status_display(),
            'assigned_to': review.legist.user.get_full_name() if review.legist else '',
            'comments': review.comments or '',
            'content': self._latest_content(norme),
        }

    def _sync_vote_progression(self):
        candidates = Norme.objects.filter(status__in=['DRAFT', 'INTERNAL_REVIEW', 'CTM_REVIEW']).prefetch_related('votes')
        promoted = []
        with transaction.atomic():
            for norme in candidates:
                if promote_norme_to_ctc_if_vote_passes(norme):
                    promoted.append(norme.id)
        return promoted

    @action(detail=False, methods=['get'], url_path='workspace')
    def workspace(self, request):
        """Données serveur pour Processus ISO + Portail Public des Normes."""
        promoted = []  # Une consultation ne déclenche pas de transition métier.
        normes = Norme.objects.select_related('ctm', 'wg', 'ctc_processus').prefetch_related('votes').all()
        return Response({
            'steps': self.WORKFLOW_STEPS,
            'promoted_norme_ids': promoted,
            'normes': [self._norme_payload(norme) for norme in normes],
        })

    @action(detail=False, methods=['get'], url_path='legistique-workspace')
    def legistique_workspace(self, request):
        """Données du bureau légistique, visibles uniquement aux membres CTC."""
        expert = self._jurist(request.user)
        if not expert:
            # Réponse normale (pas 403) : l'interface affiche l'état « accès
            # refusé » sans polluer les journaux à chaque chargement de page.
            return Response({'can_access': False, 'reviews': []})

        reviews = LegisticReview.objects.select_related('norme', 'norme__ctm', 'norme__wg', 'legist__user').filter(
            norme__circuit_version='LEGACY', norme__ctc_processus__current_stage='MULTI_REVIEW',
            status__in=['PENDING', 'ASSIGNED', 'IN_REVIEW']
        ).filter(Q(legist=expert) | Q(legist__isnull=True))
        return Response({
            'can_access': True,
            'reviews': [self._review_payload(review) for review in reviews],
        })

    @action(detail=True, methods=['post'], url_path='assign-self')
    @transaction.atomic
    def assign_self(self, request, pk=None):
        """Prise en charge par le juriste habilité, sans reprendre l’examen d’autrui."""
        review = self._locked_review()
        expert, _ = self._guard_review(request, review, ctc_required=True, allow_unassigned=True)
        review.legist = expert
        review.status = 'IN_REVIEW'
        review.review_start_date = review.review_start_date or date.today()
        review.save(update_fields=['legist', 'status', 'review_start_date', 'updated_at'])
        return Response(self._review_payload(review))

    @action(detail=True, methods=['post'], url_path='validate-ctc')
    @transaction.atomic
    def validate_ctc(self, request, pk=None):
        """Valide uniquement l’examen attribué au juriste, dans la phase CTC autorisée."""
        review = self._locked_review()
        _, processus = self._guard_review(request, review, ctc_required=True)
        comments = request.data.get('comments', '')
        content = request.data.get('content', '')
        if not isinstance(comments, str) or not comments.strip():
            raise ValidationError({'comments': 'Un avis légistique motivé est obligatoire.'})
        if not isinstance(content, str):
            raise ValidationError({'content': 'Le contenu doit être un texte.'})
        norme = review.norme
        review.status = 'REVIEW_COMPLETED'
        review.comments = comments.strip()
        review.review_end_date = date.today()
        review.approval_date = date.today()
        review.save(update_fields=['status', 'comments', 'review_end_date', 'approval_date', 'updated_at'])
        if content:
            latest = norme.get_latest_version()
            norme.versions.create(
                version_number=(latest.version_number + 1) if latest else 1,
                title=norme.title, content=content,
                summary='Validation CTC - toilettage légistique',
                is_draft=False, version_author=request.user,
            )
        reviews_completed = processus.check_all_reviews()
        payload = self._review_payload(review)
        payload.update({'ctc_stage': processus.current_stage, 'reviews_completed': reviews_completed})
        return Response(payload)

    @action(detail=False, methods=['post'], url_path='set-step')
    @transaction.atomic
    def set_step(self, request):
        """Compatibilité de l'écran de suivi : aucune transition CTC parallèle."""
        from apps.governance.ctc_workflow import (
            validate_intake, transmit_to_pilotage, CTCWorkflowConflict, CTCWorkflowLocked,
        )
        from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
        from django.core.exceptions import ValidationError as DjangoValidationError
        expert = self._coordinator(request.user)
        if PlatformFreeze.get_solo().is_locked:
            raise ReviewLocked()
        try:
            step = int(request.data.get('step', 0))
            norme_id = int(request.data.get('norme_id', 0))
        except (TypeError, ValueError):
            raise ValidationError({'detail': 'Norme et phase doivent être des identifiants valides.'})
        norme = get_object_or_404(Norme, pk=norme_id)
        if norme.circuit_version != 'LEGACY':
            raise ReviewConflict('Utiliser le circuit Phoenix pour ce dossier.')
        if step not in (2, 3, 5):
            raise PermissionDenied('Utiliser la décision institutionnelle dédiée pour cette phase.')
        try:
            if step in (3, 5):
                process = get_object_or_404(CTCProcessus, norme=norme)
                if step == 3:
                    validate_intake(process, expert)
                    if norme.status == 'CTM_REVIEW':
                        norme.transition_to('LEGISTIC_REVIEW')
                        norme.legistic_review_date = date.today()
                        norme.save(update_fields=['legistic_review_date', 'updated_at'])
                else:
                    transmit_to_pilotage(process, expert)
                norme.refresh_from_db()
            else:
                norme = Norme.objects.select_for_update().get(pk=norme.pk)
                if not promote_norme_to_ctc_if_vote_passes(norme):
                    raise ReviewConflict('Un vote favorable et une norme en revue initiale sont requis.')
        except CTCWorkflowLocked as exc:
            raise ReviewLocked(str(exc)) from exc
        except CTCWorkflowConflict as exc:
            raise ReviewConflict('; '.join(exc.messages)) from exc
        except DjangoPermissionDenied as exc:
            raise PermissionDenied(str(exc)) from exc
        except DjangoValidationError as exc:
            raise ValidationError(exc.messages) from exc
        return Response(self._norme_payload(norme))

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Récupérer tous les toilettages en attente"""
        reviews = self.get_queryset().filter(status__in=['PENDING', 'ASSIGNED'])
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def in_review(self, request):
        """Récupérer tous les toilettages en cours"""
        reviews = self.get_queryset().filter(status='IN_REVIEW')
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def start_review(self, request, pk=None):
        """Démarrer le toilettage légistique (assigner légiste)"""
        review = self._locked_review()
        if PlatformFreeze.get_solo().is_locked:
            raise ReviewLocked()
        if review.norme.circuit_version != 'LEGACY':
            raise ReviewConflict('Utiliser le circuit Phoenix pour ce dossier.')
        process = CTCProcessus.objects.select_for_update().filter(norme=review.norme).first()
        if process:
            self._coordinator(request.user)
            if process.current_stage != 'MULTI_REVIEW' or process.returned_to_sc_at:
                raise ReviewConflict('Le dossier n’est pas dans la phase des examens parallèles.')

        if review.status not in ['PENDING']:
            return Response(
                {'error': f'Cannot start review with status {review.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            legist = serializer.validated_data['legist']
            if legist.status != 'ACTIVE' or not legist.user.is_active or (process and not self._jurist(legist.user)):
                raise ValidationError({'legist': 'Un légiste actif et habilité est requis.'})
            review.legist = legist
            review.comments = serializer.validated_data.get('comments', '')
            review.status = 'ASSIGNED'
            review.review_start_date = date.today()
            review.save()

            return Response(
                LegisticReviewDetailSerializer(review).data,
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def complete_review(self, request, pk=None):
        """Compléter le toilettage légistique"""
        review = self._locked_review()
        _, process = self._guard_review(request, review)

        if review.status not in ['ASSIGNED', 'IN_REVIEW']:
            return Response(
                {'error': f'Cannot complete review with status {review.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            if process and not (serializer.validated_data.get('comments') or '').strip():
                raise ValidationError({'comments': 'Un avis légistique motivé est obligatoire.'})
            review.status = 'REVIEW_COMPLETED'
            review.approval_date = serializer.validated_data.get('approval_date', date.today())
            if serializer.validated_data.get('comments'):
                review.comments = serializer.validated_data['comments']
            review.review_end_date = date.today()
            review.save()

            review.norme.status = 'LEGISTIC_REVIEW'
            review.norme.legistic_review_date = date.today()
            review.norme.save()

            processus = CTCProcessus.objects.filter(norme=review.norme).first()
            reviews_completed = processus.check_all_reviews() if processus else False

            return Response(
                {
                    **LegisticReviewDetailSerializer(review).data,
                    'ctc_stage': processus.current_stage if processus else None,
                    'reviews_completed': reviews_completed,
                },
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def reject_review(self, request, pk=None):
        """Rejeter le toilettage légistique"""
        review = self._locked_review()
        _, process = self._guard_review(request, review)

        if review.status not in ['PENDING', 'ASSIGNED', 'IN_REVIEW']:
            return Response(
                {'error': f'Cannot reject review with status {review.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            if not (serializer.validated_data.get('comments') or '').strip():
                raise ValidationError({'comments': 'Le refus doit être motivé.'})
            review.status = 'REJECTED'
            review.comments = serializer.validated_data.get('comments', '')
            review.review_end_date = date.today()
            review.save()

            if not process:
                review.norme.status = 'INTERNAL_REVIEW'
                review.norme.save()

            return Response(
                LegisticReviewDetailSerializer(review).data,
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def my_reviews(self, request):
        """Récupérer les toilettages assignés à l'utilisateur"""
        if not hasattr(request.user, 'expert_profile'):
            return Response(
                {'error': 'You are not an expert'},
                status=status.HTTP_403_FORBIDDEN
            )

        expert = request.user.expert_profile
        reviews = self.get_queryset().filter(legist=expert)
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
