"""Téléchargement contrôlé des documents (authentification obligatoire)."""
import os

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from .models import DocumentDownloadEvent, DocumentFile


def can_download_document(user, document):
    """Autorise un téléchargement uniquement à un utilisateur authentifié actif.

    - superutilisateurs et membres de la console : tout ;
    - auteur du dépôt (ou expert lié) : ses propres documents ;
    - documents marqués publics : tout utilisateur authentifié.
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True

    from apps.dashboard.console_permissions import has_console_access

    if has_console_access(user):
        return True
    if document.uploaded_by_id == user.id:
        return True
    expert = getattr(user, 'expert_profile', None)
    if expert is not None and document.expert_id == expert.id:
        return True
    return bool(document.is_public)


@login_required(login_url='web:expert_login')
def download_document(request, pk):
    document = get_object_or_404(DocumentFile, pk=pk)
    if not can_download_document(request.user, document):
        raise PermissionDenied("Téléchargement non autorisé.")
    if not document.file:
        raise Http404("Ce document ne possède pas de fichier.")

    filename = document.title or os.path.basename(document.file.name)
    response = FileResponse(
        document.file.open('rb'),
        as_attachment=True,
        filename=filename,
        content_type=document.mime_type or 'application/octet-stream',
    )
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'

    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    ip_address = forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR')
    DocumentDownloadEvent.objects.create(
        user=request.user,
        document=document,
        ip_address=ip_address or None,
        user_agent=(request.META.get('HTTP_USER_AGENT') or '')[:2000],
    )
    return response
