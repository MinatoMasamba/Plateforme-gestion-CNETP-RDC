"""Consultation des soumissions de normes par le secrétaire du WG."""

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render

from apps.norms.models import Norme


def _secretary(request):
    expert = getattr(request.user, 'expert_profile', None)
    if not expert or expert.status != 'ACTIVE':
        raise PermissionDenied('Un secrétaire WG actif est requis.')
    return expert


@login_required(login_url='/se-connecter/')
def norm_intake_queue(request):
    expert = _secretary(request)
    submissions = (Norme.objects.filter(wg__secretary=expert, intake_status='PENDING')
                   .select_related('ctm', 'wg', 'created_by').order_by('-created_at'))
    return render(request, 'expert/norm_intake_queue.html', {'submissions': submissions})


@login_required(login_url='/se-connecter/')
def norm_intake_detail(request, pk):
    expert = _secretary(request)
    norme = get_object_or_404(
        Norme.objects.select_related('ctm', 'wg', 'created_by'),
        pk=pk, wg__secretary=expert, intake_status='PENDING',
    )
    version = norme.versions.order_by('-version_number').first()
    return render(request, 'expert/norm_intake_detail.html', {'norme': norme, 'version': version})
