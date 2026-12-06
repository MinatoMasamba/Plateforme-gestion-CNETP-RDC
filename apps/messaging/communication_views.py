"""Interface console du centre de communication et d'archivage CNE-ITP."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.dashboard.console_permissions import console_required

from .communication_forms import (
    ApprovalForm,
    ArchiveSearchForm,
    AttachmentUploadForm,
    AudienceForm,
    CampaignForm,
    SendForm,
    TestSendForm,
)
from .communication_models import CommunicationCampaign, CommunicationTemplate
from .communication_services import (
    add_attachment,
    approve,
    archive_queryset,
    build_campaign_recipients,
    can_approve,
    can_manage,
    can_send,
    dashboard_counts,
    delete_attachment,
    email_content,
    export_archive_csv,
    log_event,
    recipient_counts,
    reject,
    require_archive,
    require_manage,
    resolve_audience,
    retry_failed,
    send_campaign,
    send_test,
    submit_for_approval,
)


def _ctx(request, **extra):
    context = {
        'app_label': 'messaging',
        'model_name': 'communicationcampaign',
    }
    context.update(extra)
    return context


def _get_campaign(reference):
    return get_object_or_404(CommunicationCampaign, reference=reference)


def _can_view_campaign(user, campaign):
    if can_manage(user):
        return True
    if campaign.created_by_id == user.pk or campaign.approved_by_id == user.pk:
        return True
    return campaign.recipients.filter(user=user).exists()


def _detail_context(request, campaign):
    counts = recipient_counts(campaign)
    return _ctx(
        request,
        page_title=campaign.title,
        campaign=campaign,
        counts=counts,
        report=campaign.audience_report or {},
        recipients=campaign.recipients.select_related('user').order_by('name'),
        events=campaign.events.select_related('actor').order_by('-created_at')[:60],
        versions=campaign.versions.order_by('-version_number'),
        attachments=campaign.attachments.all(),
        can_approve=can_approve(request.user) and campaign.status == CommunicationCampaign.Status.PENDING_APPROVAL,
        can_send=can_send(request.user) and campaign.status in (CommunicationCampaign.Status.APPROVED, CommunicationCampaign.Status.DRAFT),
        test_form=TestSendForm(initial={'email': campaign.test_email or request.user.email}),
        approval_form=ApprovalForm(),
        send_form=SendForm(),
    )


@console_required
def communication_home(request):
    require_manage(request.user)
    counts = dashboard_counts(request.user)
    campaigns = CommunicationCampaign.objects.select_related('official_communique').order_by('-created_at')[:60]
    return render(request, 'messaging/console/communication_home.html', _ctx(
        request,
        page_title='Communications officielles',
        counts=counts,
        campaigns=campaigns,
    ))


@console_required
def communication_create(request):
    require_manage(request.user)
    initial = {}
    template = None
    template_code = (request.GET.get('modele') or '').strip()
    if template_code:
        template = CommunicationTemplate.objects.filter(code=template_code, is_active=True).first()
        if template:
            initial = {'template': template, 'subject': template.subject_template, 'body_html': template.html_body, 'body_text': template.text_body}
    if request.method == 'POST':
        form = CampaignForm(request.POST)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.created_by = request.user
            campaign.updated_by = request.user
            campaign.sender_name = campaign.sender_name or request.user.get_full_name() or request.user.username
            campaign.save()
            log_event(campaign, 'CREATED', request.user, title=campaign.title)
            messages.success(request, 'Brouillon créé. Vérifiez le contenu et les destinataires.')
            return redirect('console:communication_edit', reference=campaign.reference)
    else:
        form = CampaignForm(initial=initial)
    return render(request, 'messaging/console/communication_form.html', _ctx(
        request,
        page_title='Nouvelle communication',
        form=form,
        campaign=None,
        templates=CommunicationTemplate.objects.filter(is_active=True),
        mode='create',
    ))


@console_required
def communication_edit(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        messages.warning(request, 'Seul un brouillon peut être modifié. Créez une nouvelle version pour un contenu déjà soumis.')
        return redirect('console:communication_detail', reference=campaign.reference)
    if request.method == 'POST':
        form = CampaignForm(request.POST, instance=campaign)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.updated_by = request.user
            campaign.save()
            log_event(campaign, 'CONTENT_UPDATED', request.user)
            messages.success(request, 'Contenu enregistré.')
            return redirect('console:communication_detail', reference=campaign.reference)
    else:
        form = CampaignForm(instance=campaign)
    return render(request, 'messaging/console/communication_form.html', _ctx(
        request,
        page_title='Modifier la communication',
        form=form,
        campaign=campaign,
        templates=CommunicationTemplate.objects.filter(is_active=True),
        mode='edit',
    ))


def _audience_initial(campaign):
    audience = campaign.audience or {}
    return {
        'all_eligible_experts': audience.get('all_eligible_experts', False),
        'include_st_coordination': audience.get('include_st_coordination', False),
        'sc_ids': audience.get('sc_ids', []),
        'gt_ids': audience.get('gt_ids', []),
        'role_codes': audience.get('role_codes', []),
        'manual_entries': '\n'.join(audience.get('manual_entries', [])),
    }


@console_required
def communication_audience(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        messages.warning(request, 'Les destinataires sont figés après la soumission.')
        return redirect('console:communication_detail', reference=campaign.reference)
    if request.method == 'POST':
        form = AudienceForm(request.POST)
        if form.is_valid():
            campaign.audience = form.audience_payload()
            campaign.updated_by = request.user
            campaign.save(update_fields=['audience', 'updated_by', 'updated_at'])
            report = build_campaign_recipients(campaign, request.user)
            log_event(campaign, 'AUDIENCE_UPDATED', request.user, retained=report['retained_count'], excluded=report['excluded_count'])
            messages.success(request, f"Destinataires recalculés : {report['retained_count']} retenus, {report['excluded_count']} exclus.")
            return redirect('console:communication_detail', reference=campaign.reference)
    else:
        form = AudienceForm(initial=_audience_initial(campaign))
    preview = resolve_audience(campaign) if campaign.audience else None
    return render(request, 'messaging/console/communication_audience.html', _ctx(
        request,
        page_title='Destinataires',
        campaign=campaign,
        form=form,
        preview=preview,
    ))


@console_required
def communication_attachments(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        messages.warning(request, 'Les pièces jointes sont figées après la soumission.')
        return redirect('console:communication_detail', reference=campaign.reference)
    if request.method == 'POST':
        uploaded = request.FILES.getlist('files')
        if not uploaded:
            messages.error(request, 'Sélectionnez au moins un fichier.')
        for upload in uploaded:
            try:
                add_attachment(campaign, upload, request.user)
                messages.success(request, f'Pièce jointe ajoutée : {upload.name}.')
            except ValidationError as exc:
                messages.error(request, f'{upload.name} : {", ".join(exc.messages)}')
        return redirect('console:communication_attachments', reference=campaign.reference)
    return render(request, 'messaging/console/communication_attachments.html', _ctx(
        request,
        page_title='Pièces jointes',
        campaign=campaign,
        attachments=campaign.attachments.all(),
    ))


@console_required
def communication_detail(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    return render(request, 'messaging/console/communication_detail.html', _detail_context(request, campaign))


@console_required
def communication_preview(request, reference):
    campaign = _get_campaign(reference)
    if not _can_view_campaign(request.user, campaign):
        raise PermissionDenied
    recipient = campaign.recipients.select_related('user').first()
    _subject, _text, html = email_content(campaign, recipient)
    response = HttpResponse(html)
    response['Cache-Control'] = 'private, no-store'
    return response


@login_required(login_url='web:expert_login')
def communication_attachment_download(request, reference, pk):
    campaign = _get_campaign(reference)
    if not _can_view_campaign(request.user, campaign):
        raise PermissionDenied
    attachment = get_object_or_404(campaign.attachments, pk=pk)
    try:
        stream = attachment.file.open('rb')
    except (FileNotFoundError, OSError, ValueError):
        raise Http404('Pièce jointe introuvable.')
    response = FileResponse(stream, as_attachment=True, filename=attachment.original_filename)
    response['Content-Type'] = attachment.mime or 'application/octet-stream'
    response['Cache-Control'] = 'private, no-store'
    return response


@console_required
@require_POST
def communication_attachment_delete(request, reference, pk):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    attachment = get_object_or_404(campaign.attachments, pk=pk)
    try:
        delete_attachment(attachment, request.user)
        messages.success(request, 'Pièce jointe supprimée.')
    except ValidationError as exc:
        messages.error(request, '; '.join(exc.messages))
    return redirect('console:communication_attachments', reference=campaign.reference)


@console_required
@require_POST
def communication_recalculate(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        messages.error(request, 'Le recalcul est réservé aux brouillons.')
        return redirect('console:communication_detail', reference=campaign.reference)
    try:
        report = build_campaign_recipients(campaign, request.user)
        messages.success(request, f"Destinataires recalculés : {report['retained_count']} retenus, {report['excluded_count']} exclus.")
    except ValidationError as exc:
        messages.error(request, '; '.join(exc.messages))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_submit(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    try:
        submit_for_approval(campaign, request.user)
        messages.success(request, 'Communication soumise à approbation.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_approve(request, reference):
    campaign = _get_campaign(reference)
    form = ApprovalForm(request.POST)
    comment = form.cleaned_data.get('comment', '') if form.is_valid() else ''
    try:
        approve(campaign, request.user, comment)
        messages.success(request, 'Communication approuvée.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_reject(request, reference):
    campaign = _get_campaign(reference)
    form = ApprovalForm(request.POST)
    comment = form.cleaned_data.get('comment', '') if form.is_valid() else ''
    try:
        reject(campaign, request.user, comment)
        messages.success(request, 'Communication renvoyée en brouillon.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_test(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    form = TestSendForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Adresse de test invalide.')
        return redirect('console:communication_detail', reference=campaign.reference)
    try:
        address = send_test(campaign, request.user, form.cleaned_data['email'])
        messages.success(request, f'Message de test envoyé à {address}.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_send(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    form = SendForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'La confirmation explicite est obligatoire avant l’envoi collectif.')
        return redirect('console:communication_detail', reference=campaign.reference)
    try:
        send_campaign(campaign, request.user, confirm=True)
        messages.success(request, 'Envoi collectif lancé. Consultez le suivi pour connaître le résultat fournisseur.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_retry(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    try:
        count = retry_failed(campaign, request.user)
        messages.success(request, f'Relance programmée pour {count} destinataire(s) en échec uniquement.')
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    return redirect('console:communication_detail', reference=campaign.reference)


@console_required
@require_POST
def communication_delete(request, reference):
    require_manage(request.user)
    campaign = _get_campaign(reference)
    if campaign.status != CommunicationCampaign.Status.DRAFT:
        messages.error(request, 'Seul un brouillon peut être supprimé.')
        return redirect('console:communication_detail', reference=campaign.reference)
    log_event(campaign, 'DELETED', request.user, title=campaign.title)
    campaign.delete()
    messages.success(request, 'Brouillon supprimé.')
    return redirect('console:communication_home')


@console_required
def communication_archive(request):
    require_archive(request.user)
    form = ArchiveSearchForm(request.GET or None)
    params = {
        'q': request.GET.get('q', ''),
        'kind': request.GET.get('kind', ''),
        'from': request.GET.get('date_from', ''),
        'to': request.GET.get('date_to', ''),
    }
    campaigns = archive_queryset(request.user, params)
    return render(request, 'messaging/console/communication_archive.html', _ctx(
        request,
        page_title='Archives des communications',
        form=form,
        campaigns=campaigns[:500],
        total=campaigns.count(),
    ))


@console_required
def communication_archive_export(request):
    require_archive(request.user)
    params = {
        'q': request.GET.get('q', ''),
        'kind': request.GET.get('kind', ''),
        'from': request.GET.get('date_from', ''),
        'to': request.GET.get('date_to', ''),
    }
    campaigns = archive_queryset(request.user, params)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f"attachment; filename=communications-{timezone.now():%Y%m%d-%H%M}.csv"
    export_archive_csv(campaigns, response)
    return response
