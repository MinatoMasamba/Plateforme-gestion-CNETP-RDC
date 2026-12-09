"""Espace WG actif : convocations existantes et pièces privées de travail."""
import logging

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from apps.documents.group_documents import access, save_upload, storage
from apps.documents.models import GroupDocument
from apps.governance.models import WG
from apps.meetings.models import Reunion

logger = logging.getLogger(__name__)


class DocumentForm(forms.Form):
    title = forms.CharField(label='Titre du document', max_length=255)
    file = forms.FileField(label='Fichier', help_text='PDF, DOCX, XLSX, TXT, PNG ou JPEG · 20 Mo maximum')


@login_required(login_url='/se-connecter/')
@never_cache
@require_http_methods(['GET', 'POST'])
def workspace(request, pk):
    group = get_object_or_404(WG.objects.select_related('ctm'), pk=pk)
    can_read, can_write = access(request.user, group)
    if not can_read:
        return HttpResponseForbidden('Accès réservé aux membres du groupe et au bureau de sa sous-commission.')
    form = DocumentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST':
        if not can_write:
            return HttpResponseForbidden('Seuls les membres habilités de ce groupe peuvent déposer un document.')
        if form.is_valid():
            saved = None
            try:
                saved = save_upload(form.cleaned_data['file'])
                GroupDocument.objects.create(group=group, uploaded_by=request.user, title=form.cleaned_data['title'], **saved)
            except ValidationError as exc:
                form.add_error('file', exc)
            except Exception:
                if saved:
                    storage().delete(saved['storage_name'])
                logger.exception('Échec du dépôt WG %s', group.pk)
                form.add_error(None, 'Le dépôt a échoué. Le document n’a pas été enregistré. Réessayez ; si le problème persiste, signalez le titre et l’heure au point focal technique.')
            else:
                messages.success(request, 'Document déposé. Les membres habilités du groupe peuvent le télécharger.')
                return redirect('web:group_workspace', pk=pk)
    from api.v1.permissions import _is_reunion_officer
    from types import SimpleNamespace
    expert = request.user.expert_profile
    can_plan = _is_reunion_officer(expert, SimpleNamespace(ctm_id=group.ctm_id, ctm=group.ctm, wg_id=group.pk, wg=group))
    meetings = Reunion.objects.filter(wg=group, participants__expert=expert).distinct().order_by('-date')
    return render(request, 'reunions/group_workspace.html', {
        'group': group, 'form': form, 'can_write': can_write, 'can_plan': can_plan,
        'meetings': meetings, 'documents': group.work_documents.select_related('uploaded_by'),
    }, status=400 if request.method == 'POST' else 200)


@login_required(login_url='/se-connecter/')
@never_cache
@require_GET
def download(request, pk):
    document = get_object_or_404(GroupDocument.objects.select_related('group__ctm'), pk=pk)
    if not access(request.user, document.group)[0]:
        raise Http404
    try:
        source = storage().open(document.storage_name, 'rb')
    except FileNotFoundError:
        raise Http404('Le fichier est indisponible. Signalez ce document au point focal technique.')
    response = FileResponse(source, as_attachment=True, filename=document.filename, content_type='application/octet-stream')
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response
