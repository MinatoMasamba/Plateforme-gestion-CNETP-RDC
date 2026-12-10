"""Programme d'activité affiché dans la fiche des groupes de travail."""

from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.governance.models import Tache
from apps.meetings.models import Reunion


pytestmark = pytest.mark.django_db


def test_wg_programme_returns_real_tasks_and_upcoming_meetings(user_factory, expert_factory, wg_factory):
    user = user_factory(username="programme-reader", email="programme@example.test")
    expert = expert_factory(user=user)
    wg = wg_factory()
    other_wg = wg_factory(ctm=wg.ctm)

    Tache.objects.create(
        working_group=wg,
        titre="Rédiger la matrice technique",
        description="Documenter les exigences du groupe.",
        assigned_to=expert,
        progress=35,
    )
    Tache.objects.create(working_group=other_wg, titre="Tâche d’un autre groupe")
    Reunion.objects.create(
        type="WG",
        titre="Atelier de validation",
        wg=wg,
        ctm=wg.ctm,
        organisateur=expert,
        date=timezone.now() + timedelta(days=2),
        status="PLANNED",
    )
    Reunion.objects.create(
        type="WG",
        titre="Ancienne réunion",
        wg=wg,
        ctm=wg.ctm,
        organisateur=expert,
        date=timezone.now() - timedelta(days=2),
        status="COMPLETED",
    )

    api = APIClient()
    api.force_authenticate(user=user)
    response = api.get(f"/api/v1/wg/{wg.id}/programme/")

    assert response.status_code == 200
    assert [task["title"] for task in response.data["tasks"]] == ["Rédiger la matrice technique"]
    assert response.data["tasks"][0]["assignee"] == user.get_full_name()
    assert response.data["tasks"][0]["progress"] == 35
    assert [meeting["title"] for meeting in response.data["meetings"]] == ["Atelier de validation"]
