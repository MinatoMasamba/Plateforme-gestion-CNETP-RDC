"""Vue du tableau de bord exécutif du Comité de Pilotage."""
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.decorators import method_decorator
from django.views import View

from apps.governance.activity_supervision import activity_access_for

from .executive_statistics import build_executive_dashboard


def _period(request):
    today = timezone.localdate()
    end = parse_date(request.GET.get('fin', '')) or today
    start = parse_date(request.GET.get('debut', '')) or (end - timedelta(days=89))
    if start > end:
        start, end = end, start
    if (end - start).days > 370:
        start = end - timedelta(days=370)
    return start, end


@method_decorator(login_required(login_url='/se-connecter/'), name='dispatch')
class ExecutiveDashboardView(View):
    template_name = 'pilotage/executive/dashboard.html'

    def get(self, request):
        access = activity_access_for(request.user)
        if not access['can_view_aggregates']:
            raise PermissionDenied
        start, end = _period(request)
        return render(request, self.template_name, {
            'page_title': 'Tableau de bord exécutif',
            'period_start': start,
            'period_end': end,
            'executive_dashboard': True,
            'activity_access': access,
            'light_data_mode': request.GET.get('leger') == '1',
            'kinshasa_now': timezone.localtime(),
            'executive': build_executive_dashboard(start, end),
        })
