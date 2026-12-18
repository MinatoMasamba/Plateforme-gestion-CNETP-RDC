import os
import re
import subprocess
import tempfile
import zipfile
import shutil
from datetime import timedelta
from html import unescape
from xml.etree import ElementTree

from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from django.http import FileResponse, Http404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.norms.models import Norme, NormeVersion, ChangementVersion, NormeVote, NormeComment
from apps.norms.notifications import notify_working_group_norm_event, notify_norm_intake
from apps.norms.read_tracking import record_read_visit, readers_for_norm
from apps.norms.diff_utils import build_inline_diff_segments
from apps.experts.models import Expert
from apps.governance.models import WG
from .serializers import (
    NormeBasicSerializer, NormeDetailSerializer, NormeCreateUpdateSerializer,
    NormeStatusUpdateSerializer, NormeVersionSerializer, NormeVersionCreateSerializer,
    NormeFullHistorySerializer, ChangementVersionSerializer, NormeVoteSerializer,
    NormeCommentSerializer
)
from ..permissions import (
    IsCTCCoordinator, IsExpert, IsExpertOrCTC, IsExpertOfCTM,
    has_active_assignment, user_ctm_scope,
)
from ..pdf_utils import generate_norm_pdf
from .image_views import NormImageActions
from .editorial_views import NormEditorialActions
from apps.norms.editorial import require_secretary


class NormeLocked(APIException):
    status_code = status.HTTP_423_LOCKED
    default_detail = 'Cette norme est verrouillée par un autre utilisateur.'
    default_code = 'norme_locked'




class NormeViewSet(NormEditorialActions, NormImageActions, viewsets.ModelViewSet):
    """ViewSet complet pour les normes"""
    queryset = Norme.objects.select_related(
        'ctm', 'wg', 'created_by', 'updated_by'
    ).prefetch_related('versions', 'votes')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'ctm__id', 'wg__id', 'is_public']
    search_fields = ['title', 'reference_number', 'description', 'tags']
    ordering_fields = ['created_at', 'publication_date', 'reference_number']
    ordering = ['-created_at']

    TEXT_EXTENSIONS = {'.txt', '.md', '.json'}
    WORD_XML_NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    LOCK_DURATION_MINUTES = 30

    @action(detail=True, methods=['get', 'post'], url_path='reading')
    def reading(self, request, pk=None):
        """Lecteurs mesurés et battement d'une lecture dans l'espace expert."""
        norme = get_object_or_404(self.get_queryset(), pk=pk)
        if request.method == 'GET':
            readers = readers_for_norm(norme)
            return Response({'count': len(readers), 'results': [
                {'name': row['name'], 'read_at': row['read_at'].isoformat()} for row in readers
            ]})
        try:
            visit = record_read_visit(user=request.user, norme=norme,
                visit_id=request.data.get('visit_id'), visible=request.data.get('visible'))
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({'read': visit.read_at is not None, 'active_seconds': visit.active_seconds})

    @action(detail=False, methods=['get'], url_path='stored-file')
    def stored_file(self, request):
        from django.db.models import Q
        name = request.query_params.get('path', '')
        norme = self.get_queryset().filter(Q(current_version=name) | Q(jo_file=name) | Q(versions__document=name)).distinct().first() if name else None
        if not norme:
            raise Http404('Pièce introuvable dans votre périmètre.')
        candidates = [norme.current_version, norme.jo_file]
        candidates.extend(version.document for version in norme.versions.filter(document=name))
        file = next((value for value in candidates if value and value.name == name), None)
        if not file:
            raise Http404('Pièce introuvable.')
        try:
            response = FileResponse(file.open('rb'), as_attachment=True, filename=name.rsplit('/', 1)[-1])
        except OSError:
            raise Http404('La pièce conservée est indisponible.')
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response

    @action(detail=True, methods=['get'], url_path='jo-file')
    def jo_file(self, request, pk=None):
        norme = self.get_object()
        if not norme.jo_file:
            raise Http404('Aucun fichier du Journal Officiel.')
        try:
            stream = norme.jo_file.open('rb')
        except (FileNotFoundError, OSError):
            raise Http404('Le fichier du Journal Officiel est introuvable.')
        response = FileResponse(
            stream,
            as_attachment=True,
            filename=norme.jo_file.name.rsplit('/', 1)[-1],
        )
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response

    def get_queryset(self):
        """Restreindre les normes au périmètre CTM/SC de l'expert connecté.

        Un expert ne voit que les normes de sa ou ses sous-commissions. Les
        coordinateurs CTC, le staff, les superusers et la direction conservent
        une vue transverse (``user_ctm_scope`` renvoie ``None``).
        """
        qs = super().get_queryset()
        expert = getattr(self.request.user, 'expert_profile', None)
        visibility = Q(intake_status='ACCEPTED') | Q(intake_status='PENDING', created_by=self.request.user)
        if expert and expert.status == 'ACTIVE':
            visibility |= Q(intake_status='PENDING', wg__secretary=expert)
        qs = qs.filter(visibility)
        if self.action in ('publish_to_jo', 'publication_status') and self.request.user.is_minister:
            return qs
        scope = user_ctm_scope(self.request.user)
        if scope is None:
            return qs
        if not scope:
            return qs.none()
        return qs.filter(ctm_id__in=scope)

    def get_object(self):
        obj = super().get_object()
        if self.request.method not in ('GET', 'HEAD', 'OPTIONS'):
            from apps.governance.temporary_sc import ensure_operational
            ensure_operational(obj.ctm)
        return obj

    def _is_lock_active(self, norme):
        if not norme.locked_by or not norme.lock_timeout:
            return False
        return norme.lock_timeout > timezone.now()

    def _is_locked_by_other_user(self, norme, user):
        return self._is_lock_active(norme) and norme.locked_by_id != user.id

    def _acquire_lock(self, norme, user):
        norme.locked_by = user
        norme.lock_timeout = timezone.now() + timedelta(minutes=self.LOCK_DURATION_MINUTES)
        norme.save(update_fields=['locked_by', 'lock_timeout', 'updated_at'])
        return norme

    def _release_lock(self, norme, user=None):
        if user is not None and norme.locked_by_id != user.id:
            return norme
        norme.locked_by = None
        norme.lock_timeout = None
        norme.save(update_fields=['locked_by', 'lock_timeout', 'updated_at'])
        return norme

    def _check_edit_lock(self, norme, user):
        if self._is_locked_by_other_user(norme, user):
            raise NormeLocked({
                'detail': 'Cette norme est verrouillée par un autre utilisateur.',
                'locked_by': norme.locked_by.get_full_name() if norme.locked_by else None,
                'lock_timeout': norme.lock_timeout,
            })

    def perform_create(self, serializer):
        """Associer l'utilisateur actuel à la création et générer un code de classification basé sur les métadonnées"""

        scope = user_ctm_scope(self.request.user)
        ctm_obj = serializer.validated_data.get('ctm')
        if scope is not None and (ctm_obj is None or ctm_obj.id not in scope):
            raise PermissionDenied(
                "Vous ne pouvez créer une norme que dans votre sous-commission."
            )

        # Génération du code de classification unique si non fourni
        reference_number = serializer.validated_data.get('reference_number')
        if not reference_number:
            import random
            import string
            
            # Extraction des composants pour le code
            family = serializer.validated_data.get('standard_family', 'NCD')
            category = serializer.validated_data.get('category', 'GEN')
            ctm_obj = serializer.validated_data.get('ctm')
            ctm_code = f"CTM{ctm_obj.number}" if ctm_obj else "CTM0"
            
            # Normalisation de la catégorie (3 premières lettres en majuscules)
            cat_code = category[:3].upper() if category else "GEN"
            
            while True:
                # Format: [FAMILLE]-[CAT]-[CTM]-[RANDOM] (ex: NCD-QUA-CTM1-A1B2)
                random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
                candidate = f"{family}-{cat_code}-{ctm_code}-{random_suffix}"
                if not Norme.objects.filter(reference_number=candidate).exists():
                    reference_number = candidate
                    break
        
        if not serializer.validated_data['wg'].secretary_id:
            raise ValidationError({'wg': 'Ce groupe de travail doit avoir un secrétaire désigné avant la soumission.'})
        norme = serializer.save(
            created_by=self.request.user, 
            updated_by=self.request.user,
            reference_number=reference_number,
            intake_status='PENDING',
            is_public=False,
        )
        notify_norm_intake(norme)

    @action(detail=True, methods=['post'], url_path='review-intake')
    def review_intake(self, request, pk=None):
        decision = request.data.get('decision')
        if decision not in ('ACCEPTED', 'REJECTED'):
            raise ValidationError({'decision': 'Choisissez Accepter ou Refuser.'})
        reason = str(request.data.get('reason') or '').strip()
        if decision == 'REJECTED' and not reason:
            raise ValidationError({'reason': 'Indiquez le motif du refus.'})
        with transaction.atomic():
            norme = get_object_or_404(self.get_queryset().select_for_update().select_related('wg__secretary__user'), pk=pk)
            expert = getattr(request.user, 'expert_profile', None)
            if not expert or expert.status != 'ACTIVE' or norme.wg.secretary_id != expert.pk:
                raise PermissionDenied('Seul le secrétaire désigné de ce WG peut décider.')
            if norme.intake_status != 'PENDING':
                raise ValidationError({'detail': 'Cette soumission a déjà été examinée.'})
            from apps.governance.temporary_sc import ensure_operational
            ensure_operational(norme.ctm)
            norme.intake_status = decision
            norme.intake_reviewed_by = request.user
            norme.intake_reviewed_at = timezone.now()
            norme.intake_rejection_reason = reason if decision == 'REJECTED' else ''
            norme.updated_by = request.user
            fields = ['intake_status', 'intake_reviewed_by', 'intake_reviewed_at', 'intake_rejection_reason', 'updated_by', 'updated_at']
            if decision == 'REJECTED':
                norme.status = 'ARCHIVED'
                norme.is_public = False
                fields += ['status', 'is_public']
            norme.save(update_fields=fields)
            from apps.core.models import AuditLog
            AuditLog.objects.create(user=request.user, action='APPROVE' if decision == 'ACCEPTED' else 'REJECT',
                                    content_type='norms.Norme', object_id=norme.pk,
                                    object_repr=str(norme)[:200],
                                    changes={'intake_status': decision, 'reason': reason})
            notify_norm_intake(norme, decision=decision)
            if decision == 'ACCEPTED':
                transaction.on_commit(lambda: notify_working_group_norm_event(norme, event='created', actor=request.user))
        return Response(NormeDetailSerializer(norme, context={'request': request}).data)

    def perform_update(self, serializer):
        """Associer l'utilisateur actuel à la modification"""
        norme = serializer.instance
        require_secretary(self.request.user, norme)
        self._check_edit_lock(norme, self.request.user)
        if norme.intake_status == 'PENDING':
            if any(key in serializer.validated_data for key in ('ctm', 'wg')):
                raise ValidationError('Le CTM et le WG sont figés pendant la validation de la soumission.')
            if serializer.validated_data.get('is_public'):
                raise ValidationError({'is_public': 'Une norme en attente ne peut pas être publique.'})
        serializer.save(updated_by=self.request.user)

    def perform_destroy(self, instance):
        require_secretary(self.request.user, instance)
        self._check_edit_lock(instance, self.request.user)
        instance.delete()

    @action(detail=True, methods=['post'], url_path='assign-to-wg')
    def assign_to_wg(self, request, pk=None):
        """Réaffecter une norme à un autre WG de sa sous-commission."""
        from django.core.exceptions import ValidationError as DjangoValidationError

        norme = self.get_object()
        if norme.intake_status != 'ACCEPTED':
            raise ValidationError('La norme doit être acceptée par le secrétaire WG avant de changer de statut.')
        target_wg_id = request.data.get('wg')
        if target_wg_id in (None, ''):
            raise ValidationError({'wg': 'Choisissez le groupe de travail de destination.'})

        target_wg = WG.objects.filter(pk=target_wg_id, ctm_id=norme.ctm_id).first()
        if target_wg is None:
            raise ValidationError({'wg': 'Le groupe de destination doit appartenir à la même sous-commission que la norme.'})
        if norme.status in ('PUBLISHED', 'ARCHIVED'):
            raise ValidationError({'detail': 'Une norme publiée ou archivée ne peut plus être déplacée.'})
        if norme.wg_id == target_wg.pk:
            return Response(NormeDetailSerializer(norme, context={'request': request}).data)

        self._check_edit_lock(norme, request.user)
        expert = getattr(request.user, 'expert_profile', None)
        privileged = bool(
            request.user.is_superuser
            or getattr(request.user, 'is_staff', False)
            or getattr(request.user, 'is_ctc_staff', False)
        )
        if not privileged:
            source_allowed = has_active_assignment(expert, norme.ctm_id, norme.wg_id)
            target_allowed = has_active_assignment(expert, norme.ctm_id, target_wg.pk)
            if not (source_allowed or target_allowed):
                raise PermissionDenied("Vous devez être affecté au WG source ou au WG de destination.")

        norme.wg = target_wg
        norme.updated_by = request.user
        norme.save(update_fields=['wg', 'updated_by', 'updated_at'])
        return Response(NormeDetailSerializer(norme, context={'request': request}).data)

    def get_serializer_class(self):
        """Retourner le serializer approprié selon l'action"""
        if self.action == 'retrieve':
            return NormeDetailSerializer
        elif self.action == 'list':
            return NormeBasicSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return NormeCreateUpdateSerializer
        elif self.action == 'update_status':
            return NormeStatusUpdateSerializer
        elif self.action == 'history':
            return NormeFullHistorySerializer
        return NormeDetailSerializer

    def get_permissions(self):
        """Permissions granulaires"""
        if self.action in ('create_version', 'lock_norme', 'unlock_norme', 'rollback_version', 'update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsExpertOfCTM()]
        if self.action in [
            'create', 'update', 'partial_update', 'destroy', 'rollback_version',
        ]:
            return [IsExpertOrCTC(), IsExpertOfCTM()]
        elif self.action in ['update_status']:
            return [IsCTCCoordinator()]
        elif self.action in ['create_version', 'lock_norme', 'unlock_norme', 'comments', 'delete_comment', 'vote']:
            return [IsAuthenticated(), IsExpertOrCTC(), IsExpertOfCTM()]
        return [IsAuthenticated()]

    def _decode_text_bytes(self, raw):
        for encoding in ('utf-8-sig', 'utf-8', 'cp1252', 'latin-1'):
            try:
                return raw.decode(encoding)
            except UnicodeDecodeError:
                continue
        return raw.decode('utf-8', errors='replace')

    def _normalize_extracted_text(self, text):
        text = unescape(text or '')
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        text = text.replace('\x00', '')
        text = re.sub(r'[\t ]+\n', '\n', text)
        text = re.sub(r'\n{4,}', '\n\n\n', text)
        lines = text.split('\n')
        cleaned = [line.rstrip() for line in lines]
        return '\n'.join(cleaned).strip('\n')

    def _extract_docx_text(self, path):
        paragraphs = []
        with zipfile.ZipFile(path) as archive:
            xml = archive.read('word/document.xml')
        root = ElementTree.fromstring(xml)
        for paragraph in root.findall('.//w:body/w:p', self.WORD_XML_NS):
            indent_spaces = 0
            ppr = paragraph.find('w:pPr', self.WORD_XML_NS)
            if ppr is not None:
                indent = ppr.find('w:ind', self.WORD_XML_NS)
                if indent is not None:
                    left = indent.attrib.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}left')
                    if left and left.isdigit():
                        indent_spaces = max(0, int(int(left) / 240))
            chunks = []
            for node in paragraph.iter():
                tag = node.tag.rsplit('}', 1)[-1]
                if tag == 't':
                    chunks.append(node.text or '')
                elif tag == 'tab':
                    chunks.append('\t')
                elif tag == 'br':
                    chunks.append('\n')
            line = ''.join(chunks).rstrip()
            if line:
                paragraphs.append((' ' * indent_spaces) + line)
            elif paragraphs and paragraphs[-1] != '':
                paragraphs.append('')
        return '\n\n'.join(paragraphs)

    def _run_pdftotext(self, path):
        if shutil.which('pdftotext') is None:
            raise RuntimeError("L'utilitaire pdftotext n'est pas installé sur le serveur.")
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as output:
            output_path = output.name
        try:
            subprocess.run(
                ['pdftotext', '-layout', '-enc', 'UTF-8', path, output_path],
                check=True,
                capture_output=True,
                timeout=30,
            )
            with open(output_path, 'rb') as extracted:
                return self._decode_text_bytes(extracted.read())
        finally:
            if os.path.exists(output_path):
                os.remove(output_path)

    def _run_libreoffice_to_text(self, path):
        if shutil.which('libreoffice') is None:
            raise RuntimeError("LibreOffice n'est pas installé sur le serveur.")
        with tempfile.TemporaryDirectory() as outdir:
            subprocess.run(
                ['libreoffice', '--headless', '--convert-to', 'txt:Text', '--outdir', outdir, path],
                check=True,
                capture_output=True,
                timeout=45,
            )
            candidates = [name for name in os.listdir(outdir) if name.lower().endswith('.txt')]
            if not candidates:
                raise ValueError('Conversion LibreOffice sans fichier texte de sortie.')
            with open(os.path.join(outdir, candidates[0]), 'rb') as extracted:
                return self._decode_text_bytes(extracted.read())

    def _extract_uploaded_document(self, uploaded_file):
        suffix = os.path.splitext(uploaded_file.name)[1].lower()
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            for chunk in uploaded_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        try:
            if suffix in self.TEXT_EXTENSIONS:
                with open(tmp_path, 'rb') as source:
                    text = self._decode_text_bytes(source.read())
                method = 'text'
            elif suffix == '.docx':
                text = self._extract_docx_text(tmp_path)
                method = 'docx-xml'
            elif suffix == '.pdf':
                text = self._run_pdftotext(tmp_path)
                method = 'pdftotext-layout'
            elif suffix == '.doc':
                text = self._run_libreoffice_to_text(tmp_path)
                method = 'libreoffice'
            else:
                raise ValueError('Format non pris en charge.')
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        return self._normalize_extracted_text(text), method

    @action(detail=False, methods=['post'], url_path='extract_document')
    def extract_document(self, request):
        """Extraire le texte d'un document importé sans lire les binaires comme texte brut."""
        uploaded_file = request.FILES.get('document')
        if not uploaded_file:
            return Response({'detail': 'Aucun fichier fourni.'}, status=status.HTTP_400_BAD_REQUEST)

        suffix = os.path.splitext(uploaded_file.name)[1].lower()
        if suffix not in self.TEXT_EXTENSIONS | {'.pdf', '.doc', '.docx'}:
            return Response({'detail': 'Format non pris en charge.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            text, method = self._extract_uploaded_document(uploaded_file)
        except Exception as exc:
            message = str(exc)
            if 'pdftotext' in message or 'LibreOffice' in message or 'libreoffice' in message:
                detail = "L'environnement serveur ne dispose pas des outils nécessaires pour extraire ce document."
            else:
                detail = "Extraction impossible pour ce fichier. Le fichier original pourra être joint à la norme."
            return Response(
                {
                    'detail': detail,
                    'error': message,
                },
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        if not text:
            return Response(
                {
                    'detail': "Aucun texte exploitable n'a été extrait. Vérifiez que le document n'est pas scanné sans OCR.",
                    'method': method,
                },
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        return Response({
            'filename': uploaded_file.name,
            'extension': suffix.lstrip('.'),
            'method': method,
            'content': text,
            'characters': len(text),
            'lines': text.count('\n') + 1,
        })

    @action(detail=True, methods=['post'], permission_classes=[IsCTCCoordinator])
    def update_status(self, request, pk=None):
        """Mettre à jour le statut d'une norme (CTC uniquement)"""
        norme = self.get_object()
        if norme.intake_status != 'ACCEPTED':
            raise ValidationError('La norme doit être acceptée par le secrétaire WG.')
        serializer = NormeStatusUpdateSerializer(norme, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsExpertOrCTC])
    def create_version(self, request, pk=None):
        """Créer une nouvelle version d'une norme"""
        norme = self.get_object()
        initial_submission = (
            norme.intake_status == 'PENDING' and norme.created_by_id == request.user.pk
            and not norme.versions.exists()
        )
        if not initial_submission:
            require_secretary(request.user, norme)
        self._check_edit_lock(norme, request.user)

        # Vérifier les permissions
        if norme.status == 'PUBLISHED' or norme.status == 'ARCHIVED':
            return Response(
                {'detail': 'Impossible de créer une version pour une norme publiée ou archivée.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = NormeVersionCreateSerializer(
            data=request.data,
            context={'norme': norme, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        version = serializer.save()

        # La version initiale est déjà couverte par l'email de création de la
        # norme : seules les versions suivantes déclenchent un nouvel envoi.
        if version.version_number > 1 and norme.intake_status == 'ACCEPTED':
            notify_working_group_norm_event(
                norme,
                event='version',
                version=version,
                actor=request.user,
            )

        return Response(
            NormeVersionSerializer(version).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsExpertOrCTC], url_path='lock')
    def lock_norme(self, request, pk=None):
        """Verrouiller une norme pour l'édition collaborative."""
        norme = self.get_object()
        require_secretary(request.user, norme)
        if self._is_locked_by_other_user(norme, request.user):
            return Response(
                {
                    'detail': 'La norme est déjà verrouillée par un autre utilisateur.',
                    'locked_by': norme.locked_by.get_full_name() if norme.locked_by else None,
                    'lock_timeout': norme.lock_timeout,
                },
                status=status.HTTP_423_LOCKED
            )

        self._acquire_lock(norme, request.user)
        return Response(
            {
                'detail': 'Norme verrouillée.',
                'locked_by': request.user.get_full_name(),
                'lock_timeout': norme.lock_timeout,
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsExpertOrCTC], url_path='unlock')
    def unlock_norme(self, request, pk=None):
        """Déverrouiller une norme."""
        norme = self.get_object()
        if norme.locked_by_id and norme.locked_by_id != request.user.id and not request.user.is_ctc_staff:
            return Response(
                {'detail': 'Vous ne pouvez pas déverrouiller une norme verrouillée par un autre utilisateur.'},
                status=status.HTTP_403_FORBIDDEN
            )

        self._release_lock(norme, request.user if not request.user.is_ctc_staff else None)
        return Response({'detail': 'Norme déverrouillée.'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Récupérer l'historique complet d'une norme"""
        norme = self.get_object()
        serializer = NormeFullHistorySerializer(norme)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        """Génère et télécharge le PDF du contenu de la norme (dernière version)."""
        norme = self.get_object()
        pdf_bytes = generate_norm_pdf(norme)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{norme.reference_number}.pdf"'
        return response

    @action(detail=True, methods=['get'])
    def votes(self, request, pk=None):
        """Récupérer les votes de la norme ouverte."""
        votes = self.get_object().votes.select_related('voter__user', 'voter__structure')
        return Response(NormeVoteSerializer(votes, many=True).data)

    @action(detail=True, methods=['get', 'post'], permission_classes=[IsAuthenticated, IsExpertOrCTC], url_path='comments')
    def comments(self, request, pk=None):
        """Lister ou créer des commentaires internes sur une norme."""
        norme = self.get_object()

        if request.method == 'GET':
            comments = norme.comments.select_related('author', 'author__user')
            return Response(NormeCommentSerializer(comments, many=True).data)

        self._check_edit_lock(norme, request.user)

        serializer = NormeCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        expert = getattr(request.user, 'expert_profile', None)
        if not expert:
            return Response({'detail': 'Seul un expert peut commenter.'}, status=status.HTTP_403_FORBIDDEN)

        comment = serializer.save(norme=norme, author=expert)
        return Response(NormeCommentSerializer(comment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'], permission_classes=[IsAuthenticated, IsExpertOrCTC], url_path='comments/(?P<comment_id>[^/.]+)')
    def delete_comment(self, request, pk=None, comment_id=None):
        """Supprimer un commentaire interne."""
        norme = self.get_object()
        try:
            comment = norme.comments.get(pk=comment_id)
        except NormeComment.DoesNotExist:
            return Response({'detail': 'Commentaire non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        expert = getattr(request.user, 'expert_profile', None)
        if not request.user.is_ctc_staff and (not expert or comment.author_id != expert.id):
            return Response({'detail': 'Vous ne pouvez supprimer que vos propres commentaires.'}, status=status.HTTP_403_FORBIDDEN)

        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsExpert])
    def vote(self, request, pk=None):
        """Créer ou modifier le vote de l'expert connecté sur cette norme."""
        norme = self.get_object()
        if norme.status in ['PUBLISHED', 'ARCHIVED']:
            return Response({'detail': 'Le vote est clos pour cette norme.'}, status=status.HTTP_400_BAD_REQUEST)

        expert = Expert.objects.filter(user=request.user).first()
        if not expert:
            return Response({'detail': 'Seul un expert peut voter.'}, status=status.HTTP_403_FORBIDDEN)
        if not has_active_assignment(expert, norme.ctm_id, norme.wg_id):
            return Response(
                {'detail': "Une affectation officielle active au périmètre de la norme est requise."},
                status=status.HTTP_403_FORBIDDEN
            )

        choice = request.data.get('vote')
        if choice not in dict(NormeVote.VOTE_CHOICES):
            return Response({'vote': 'Choix invalide.'}, status=status.HTTP_400_BAD_REQUEST)

        vote, created = NormeVote.objects.update_or_create(
            norme=norme,
            voter=expert,
            defaults={
                'vote': choice,
                'justification': request.data.get('justification', ''),
            }
        )

        return Response(
            {
                **NormeVoteSerializer(vote).data,
                'norme_status': norme.status,
                'promoted_to_ctm': False,
                'institutional_decision_required': True,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=True, methods=['get'])
    def versions(self, request, pk=None):
        """Lister les versions d'une norme"""
        norme = self.get_object()
        versions = norme.versions.all()

        # Pagination optionnelle
        page = request.query_params.get('page', 1)
        per_page = request.query_params.get('per_page', 10)

        try:
            start = (int(page) - 1) * int(per_page)
            end = start + int(per_page)
            versions = versions[start:end]
        except (ValueError, TypeError):
            pass

        serializer = NormeVersionSerializer(versions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'], url_path='versions/(?P<version_number>[0-9]+)')
    def get_version(self, request, pk=None, version_number=None):
        """Récupérer une version spécifique"""
        norme = self.get_object()
        try:
            version = norme.versions.get(version_number=int(version_number))
            serializer = NormeVersionSerializer(version)
            return Response(serializer.data)
        except NormeVersion.DoesNotExist:
            return Response(
                {'detail': 'Version non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['get'], url_path='diff')
    def diff_versions(self, request, pk=None):
        """Comparer deux versions"""
        norme = self.get_object()
        v1 = request.query_params.get('v1')
        v2 = request.query_params.get('v2')

        if not v1 or not v2:
            return Response(
                {'detail': 'Paramètres v1 et v2 requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            v1_int = int(v1)
            v2_int = int(v2)
        except (TypeError, ValueError):
            return Response(
                {'detail': 'Paramètres v1 et v2 doivent être des numéros de version valides'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            version1 = norme.versions.get(version_number=v1_int)
            version2 = norme.versions.get(version_number=v2_int)
        except NormeVersion.DoesNotExist:
            return Response(
                {'detail': 'Une ou plusieurs versions non trouvées'},
                status=status.HTTP_404_NOT_FOUND
            )

        changes = version2.changes.filter(
            previous_version=version1
        )
        diff_segments = build_inline_diff_segments(
            version1.content_plain,
            version2.content_plain,
        )

        return Response({
            'v1': NormeVersionSerializer(version1).data,
            'v2': NormeVersionSerializer(version2).data,
            'changes': ChangementVersionSerializer(changes, many=True).data,
            'diff_segments': diff_segments,
        })

    @action(detail=True, methods=['post'], url_path='rollback-version')
    def rollback_version(self, request, pk=None):
        """Restaure une version précédente en créant une nouvelle version."""
        norme = self.get_object()
        require_secretary(request.user, norme)
        self._check_edit_lock(norme, request.user)
        version_number_to_restore = request.data.get('version_number')

        if not version_number_to_restore:
            return Response({'detail': 'Le numéro de version est requis.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            version_to_restore = norme.versions.get(version_number=int(version_number_to_restore))
        except NormeVersion.DoesNotExist:
            return Response({'detail': 'Version non trouvée.'}, status=status.HTTP_404_NOT_FOUND)

        # Créer une nouvelle version basée sur l'ancienne
        new_version_comment = f"Restauration du contenu de la version v{version_to_restore.version_number}"

        create_serializer = NormeVersionCreateSerializer(
            data={
                'content': version_to_restore.content,
                'content_format': version_to_restore.content_format,
                'comment': new_version_comment,
                'title': f"Rollback to v{version_to_restore.version_number}"
            },
            context={'norme': norme, 'request': request}
        )
        create_serializer.is_valid(raise_exception=True)
        new_version = create_serializer.save()

        return Response(
            NormeVersionSerializer(new_version).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def by_ctm(self, request, pk=None):
        """Récupérer les normes d'un CTM"""
        ctm_id = request.query_params.get('ctm_id')
        if not ctm_id:
            return Response(
                {'detail': 'ctm_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        normes = self.get_queryset().filter(ctm_id=ctm_id)
        serializer = NormeBasicSerializer(normes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_status(self, request, pk=None):
        """Récupérer les normes par statut"""
        status_filter = request.query_params.get('status')
        if not status_filter:
            return Response(
                {'detail': 'status est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        normes = self.get_queryset().filter(status=status_filter)
        serializer = NormeBasicSerializer(normes, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def publish_to_jo(self, request, pk=None):
        """Publier une norme au Journal Officiel"""
        norme = self.get_object()
        if norme.ctm_id and norme.ctm.scope_mode == 'EXERCISE':
            raise PermissionDenied('Un exercice ne peut pas faire l’objet d’une publication officielle.')

        # Vérifier que l'utilisateur est ministre ou CTC
        if not (request.user.is_minister or request.user.is_ctc_staff):
            return Response(
                {'error': 'Seul un ministre ou coordonnateur CTC peut publier'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Vérifier le statut actuel
        if norme.status not in ('ADOPTED', 'HOMOLOGATED'):
            return Response(
                {'error': f'La norme doit être en statut ADOPTED ou HOMOLOGATED, actuellement: {norme.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Récupérer les données de la requête
        jo_reference = request.data.get('jo_reference')
        jo_file = request.FILES.get('jo_file')
        publication_date = request.data.get('publication_date')

        if not jo_reference:
            return Response(
                {'error': 'jo_reference est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Mettre à jour la norme
        norme.jo_reference = jo_reference
        if jo_file:
            norme.jo_file = jo_file
        if publication_date:
            norme.publication_date = publication_date
        # Respecter le cycle de vie : ADOPTED -> HOMOLOGATED -> PUBLISHED
        if norme.status == 'ADOPTED':
            norme.transition_to('HOMOLOGATED')
        norme.transition_to('PUBLISHED')
        norme.save()

        return Response(
            NormeDetailSerializer(norme).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['get'])
    def publication_status(self, request, pk=None):
        """Récupérer le statut de publication au JO"""
        norme = self.get_object()

        data = {
            'id': norme.id,
            'title': norme.title,
            'reference_number': norme.reference_number,
            'status': norme.status,
            'is_published': norme.status == 'PUBLISHED',
            'jo_reference': norme.jo_reference or None,
            'jo_file': norme.jo_file.url if norme.jo_file else None,
            'publication_date': norme.publication_date,
        }

        return Response(data)


class NormeVersionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet de lecture pour les versions de normes"""
    queryset = NormeVersion.objects.select_related('norme', 'version_author')
    serializer_class = NormeVersionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['norme__id', 'is_draft']
    ordering_fields = ['version_number', 'created_at']
    ordering = ['-version_number']

    @action(detail=True, methods=['get'], url_path='download')
    def download(self, request, pk=None):
        version = self.get_object()
        if not version.document:
            raise Http404('Aucun document attaché à cette version.')
        try:
            stream = version.document.open('rb')
        except (FileNotFoundError, OSError):
            raise Http404('Le document de version est introuvable.')
        response = FileResponse(
            stream,
            as_attachment=True,
            filename=version.document.name.rsplit('/', 1)[-1],
        )
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response

    def get_queryset(self):
        qs = super().get_queryset()
        expert = getattr(self.request.user, 'expert_profile', None)
        visibility = Q(norme__intake_status='ACCEPTED') | Q(norme__intake_status='PENDING', norme__created_by=self.request.user)
        if expert and expert.status == 'ACTIVE':
            visibility |= Q(norme__intake_status='PENDING', norme__wg__secretary=expert)
        qs = qs.filter(visibility)
        scope = user_ctm_scope(self.request.user)
        if scope is None:
            return qs
        if not scope:
            return qs.none()
        return qs.filter(norme__ctm_id__in=scope)

    @action(detail=True, methods=['get'])
    def changes(self, request, pk=None):
        """Récupérer les changements d'une version"""
        version = self.get_object()
        changes = version.changes.all()
        serializer = ChangementVersionSerializer(changes, many=True)
        return Response(serializer.data)


class ChangementVersionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet de lecture pour les changements de version"""
    queryset = ChangementVersion.objects.filter(version__norme__circuit_version='LEGACY').select_related(
        'version__norme', 'previous_version__norme'
    )
    serializer_class = ChangementVersionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['version__norme__id', 'change_type']
    search_fields = ['section', 'new_text', 'change_reason']
    ordering_fields = ['section', 'created_at']
    ordering = ['section']

    def get_queryset(self):
        qs = super().get_queryset()
        expert = getattr(self.request.user, 'expert_profile', None)
        visibility = Q(version__norme__intake_status='ACCEPTED') | Q(version__norme__intake_status='PENDING', version__norme__created_by=self.request.user)
        if expert and expert.status == 'ACTIVE':
            visibility |= Q(version__norme__intake_status='PENDING', version__norme__wg__secretary=expert)
        qs = qs.filter(visibility)
        scope = user_ctm_scope(self.request.user)
        if scope is None:
            return qs
        if not scope:
            return qs.none()
        return qs.filter(version__norme__ctm_id__in=scope)
