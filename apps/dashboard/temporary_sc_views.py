from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.core.models import AuditLog
from apps.governance.models import CTM, TemporarySCArchive
from apps.governance.temporary_sc import close_and_archive, operational
from .console_permissions import console_required


class TemporarySCForm(forms.Form):
    name = forms.CharField(label='Nom de la SC temporaire', max_length=200)
    scope_mode = forms.ChoiceField(label='Finalité', choices=[('MISSION', 'Mission ou travail précis'), ('EXERCISE', 'Exercice / entraînement')])
    description = forms.CharField(label='Objectif et périmètre', widget=forms.Textarea(attrs={'rows': 3}))
    opens_at = forms.DateTimeField(label='Ouverture', widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    closes_at = forms.DateTimeField(label='Fermeture automatique', widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))

    def clean(self):
        data = super().clean()
        if data.get('closes_at') and data.get('opens_at'):
            if data['closes_at'] <= data['opens_at'] or data['closes_at'] <= timezone.now():
                raise forms.ValidationError('La fermeture doit être future et postérieure à l’ouverture.')
        return data


@console_required
@require_http_methods(['GET', 'POST'])
def temporary_sc(request):
    if not request.user.has_perm('governance.view_ctm'):
        raise PermissionDenied
    can_create = request.user.has_perm('governance.add_ctm')
    form = TemporarySCForm(request.POST or None)
    if request.method == 'POST':
        if not can_create:
            raise PermissionDenied
        if form.is_valid():
            with transaction.atomic():
                number = max(1000, (CTM.objects.aggregate(n=Max('number'))['n'] or 0) + 1)
                sc = CTM(number=number, **form.cleaned_data, created_by=request.user, updated_by=request.user)
                sc.full_clean()
                sc.save()
                AuditLog.objects.create(user=request.user, action='CREATE', content_type='governance.CTM',
                    object_id=sc.pk, object_repr=str(sc), changes={'mode': sc.scope_mode, 'opens_at': sc.opens_at.isoformat(), 'closes_at': sc.closes_at.isoformat()})
            return redirect('console:temporary_sc')
    rows = []
    for sc in CTM.objects.exclude(scope_mode='PERMANENT').order_by('-pk'):
        expired = bool(sc.closes_at and sc.closes_at <= timezone.now())
        if expired:
            try:
                close_and_archive(sc)
            except Exception:
                messages.warning(request, f'{sc.name} : accès fermé ; archivage en attente de reprise.')
            sc.refresh_from_db()
        archive = TemporarySCArchive.objects.filter(ctm=sc).first()
        rows.append({'sc': sc, 'archive': archive, 'open': operational(sc), 'expired': expired})
    return render(request, 'dashboard/console/temporary_sc.html', {
        'page_title': 'SC temporaires', 'form': form, 'rows': rows, 'can_create': can_create,
    })


@console_required
@require_http_methods(['GET'])
def temporary_sc_archive(request, pk):
    if not request.user.has_perm('governance.view_temporaryscarchive'):
        raise PermissionDenied
    archive = get_object_or_404(TemporarySCArchive, ctm_id=pk)
    response = FileResponse(archive.bundle.open('rb'), as_attachment=True, filename=f'archive-sc-{pk}.zip')
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response
