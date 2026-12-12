"""Actions du même ViewSet : périmètre de lecture et droits éditoriaux existants."""
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.norms.image_assets import prepare_image
from apps.norms.models import NormeImage
from ..permissions import IsExpertOrCTC, IsExpertOfCTM


class NormImageActions:
    @action(detail=True, methods=['post'], url_path='images')
    def upload_image(self, request, pk=None):
        norme = self.get_object()
        from apps.norms.editorial import require_secretary
        require_secretary(request.user, norme)
        for permission in (IsExpertOfCTM(),):
            if not permission.has_permission(request, self) or not permission.has_object_permission(request, self, norme):
                raise PermissionDenied("Vous ne pouvez pas modifier ce document.")
        self._check_edit_lock(norme, request.user)
        if norme.status in {'PUBLISHED', 'ARCHIVED'}:
            raise ValidationError('Ce document ne peut plus être modifié.')
        file, width, height = prepare_image(request.FILES.get('image'))
        asset = NormeImage(norme=norme, uploaded_by=request.user, width=width, height=height)
        asset.file.save('illustration.png', file, save=False)
        try:
            asset.save()
        except Exception:
            asset.file.delete(save=False)
            raise
        return Response({'id': asset.pk.hex, 'norme': norme.pk, 'width': width, 'height': height,
                         'url': f'/api/v1/norms/{norme.pk}/images/{asset.pk.hex}/'}, status=201)

    @action(detail=True, methods=['get'], url_path=r'images/(?P<image_id>[0-9a-f]{32})')
    def image(self, request, pk=None, image_id=None):
        norme = self.get_object()
        asset = get_object_or_404(NormeImage, norme=norme, pk=image_id)
        try:
            stream = asset.file.open('rb')
        except OSError as exc:
            raise Http404('Illustration introuvable.') from exc
        response = FileResponse(stream, content_type='image/png')
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response
