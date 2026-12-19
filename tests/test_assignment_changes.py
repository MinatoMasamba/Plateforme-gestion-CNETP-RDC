from datetime import date

import pytest
from django.contrib.auth.models import Group
from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.core import mail
from django.urls import reverse

from apps.dashboard.console_permissions import console_group_name

from apps.core.models import AuditLog, User
from apps.experts.models import Expert, Structure
from apps.governance.assignment_service import (
    decide_assignment_change, request_assignment_change,
)
from apps.governance.models import (
    Affectation, CTM, AffectationSousCommission, GroupeCible, Organe,
    OrganisationVersion, WG,
)
from apps.norms.models import Norme


pytestmark = pytest.mark.django_db


def user_with_expert(username, **user_fields):
    user = User.objects.create_user(username, password='secret', **user_fields)
    structure = Structure.objects.order_by('pk').first() or Structure.objects.create(
        name='Structure test', acronym='STT', category='ADMIN',
    )
    return user, Expert.objects.create(
        user=user, structure=structure, status='ACTIVE',
    )


def legacy_targets():
    old_ctm = CTM.objects.create(number=1, name='CTM ancienne', description='')
    new_ctm = CTM.objects.create(number=2, name='CTM nouvelle', description='')
    old_wg = WG.objects.create(ctm=old_ctm, number=1, name='WG ancien')
    new_wg = WG.objects.create(ctm=new_ctm, number=1, name='WG nouveau')
    return old_ctm, old_wg, new_ctm, new_wg


def test_request_does_not_apply_and_requester_cannot_approve():
    user, expert = user_with_expert('expert-request', is_ctc_staff=True)
    old_ctm, old_wg, new_ctm, new_wg = legacy_targets()
    expert.ctm = old_ctm
    expert.save(update_fields=['ctm'])
    old = Affectation.objects.create(
        expert=expert, ctm=old_ctm, wg=old_wg, effective_from=date(2026, 1, 1),
    )

    change = request_assignment_change(
        expert=expert, requester=user, circuit='LEGACY',
        ctm=new_ctm, wg=new_wg, effective_from=date(2026, 12, 1),
        reason='Transfert pour le chantier', evidence_reference='DEC-42',
    )

    assert change.status == 'PENDING'
    old.refresh_from_db()
    expert.refresh_from_db()
    assert old.status == 'ACTIVE'
    assert expert.ctm_id == old_ctm.pk
    assert Affectation.objects.filter(expert=expert, ctm=new_ctm).count() == 0
    with pytest.raises(PermissionDenied):
        decide_assignment_change(
            change=change, actor=user, approved=True,
            decision_reference='DEC-43',
        )


def test_legacy_approval_is_atomic_and_preserves_history_and_work_link():
    requester, expert = user_with_expert('expert-transfer')
    approver, _ = user_with_expert('legacy-approver', is_ctc_staff=True)
    old_ctm, old_wg, new_ctm, new_wg = legacy_targets()
    old = Affectation.objects.create(
        expert=expert, ctm=old_ctm, wg=old_wg, effective_from=date(2026, 1, 1),
    )
    work = Norme.all_objects.create(
        title='Travail lié', reference_number='CNETP-TR-1',
        description='Test', ctm=old_ctm, wg=old_wg,
    )
    change = request_assignment_change(
        expert=expert, requester=requester, circuit='LEGACY',
        ctm=new_ctm, wg=new_wg, effective_from=date(2026, 12, 1),
        reason='Transfert justifié', evidence_reference='PV-12', works=[work],
    )

    decide_assignment_change(
        change=change, actor=approver, approved=True,
        decision_reference='DEC-12', decision_reason='Accord du rôle LEGACY',
    )

    old.refresh_from_db()
    change.refresh_from_db()
    expert.refresh_from_db()
    new = Affectation.objects.get(expert=expert)
    assert old.status == 'ENDED'
    assert old.effective_to == date(2026, 12, 1)
    assert new.ctm_id == new_ctm.pk and new.wg_id == new_wg.pk
    assert new.effective_from == date(2026, 12, 1)
    assert change.old_ctm_id == old_ctm.pk and change.old_wg_id == old_wg.pk
    assert list(change.works.values_list('pk', flat=True)) == [work.pk]
    assert change.application == {'ended': [old.pk], 'created': [new.pk]}
    assert change.decision_actor_id == approver.pk
    assert AuditLog.objects.filter(
        content_type='governance.ExpertAssignmentChange', action='APPROVE',
    ).exists()


def test_phoenix_and_legacy_decision_roles_remain_distinct():
    requester, expert = user_with_expert('phoenix-expert')
    legacy_actor, _ = user_with_expert('only-legacy-actor', is_ctc_staff=True)
    phoenix_actor, _ = user_with_expert('only-phoenix-actor')
    phoenix_actor.user_permissions.add(Permission.objects.get(
        codename='approve_phoenix_assignment',
    ))
    version = OrganisationVersion.objects.create(
        code='phoenix-test', name='Phoenix test', source_document='Rapport test',
    )
    old_sc = Organe.objects.create(
        version=version, code='SC-OLD', name='Ancienne SC', type='SC',
        source_reference='Test',
    )
    new_sc = Organe.objects.create(
        version=version, code='SC-NEW', name='Nouvelle SC', type='SC',
        source_reference='Test',
    )
    old_gt = GroupeCible.objects.create(
        sc=old_sc, code='GT-OLD', name='Ancien GT', activity='PRODUCTION',
        source_reference='Test',
    )
    new_gt = GroupeCible.objects.create(
        sc=new_sc, code='GT-NEW', name='Nouveau GT', activity='PRODUCTION',
        source_reference='Test',
    )
    old = AffectationSousCommission.objects.create(
        version=version, expert=expert, sc=old_sc, gt=old_gt,
        source_key='old-phoenix', batch_reference='test', source_kind='REPORT_PROPOSAL',
        status='MIGRATED', is_primary=True, migration_reference='MIG-1',
        source_database_sha256='0' * 64, effective_from=date(2026, 1, 1),
        source_snapshot={'source': 'test'},
    )
    change = request_assignment_change(
        expert=expert, requester=requester, circuit='PHOENIX',
        version=version, sc=new_sc, gt=new_gt,
        effective_from=date(2026, 12, 1), reason='Réorientation',
        evidence_reference='PV-PHOENIX',
    )

    with pytest.raises(PermissionDenied):
        decide_assignment_change(
            change=change, actor=legacy_actor, approved=True,
            decision_reference='PHX-1',
        )
    decide_assignment_change(
        change=change, actor=phoenix_actor, approved=True,
        decision_reference='PHX-2', decision_reason='Accord Phoenix',
    )

    old.refresh_from_db()
    new = AffectationSousCommission.objects.get(expert=expert, status='MIGRATED')
    assert old.status == 'ENDED'
    assert new.sc_id == new_sc.pk and new.gt_id == new_gt.pk
    assert new.effective_from == date(2026, 12, 1)


def test_rejection_requires_reason_and_keeps_assignment_unchanged():
    requester, expert = user_with_expert('rejected-expert')
    approver, _ = user_with_expert('rejecting-legacy', is_ctc_staff=True)
    old_ctm, old_wg, new_ctm, new_wg = legacy_targets()
    old = Affectation.objects.create(expert=expert, ctm=old_ctm, wg=old_wg)
    change = request_assignment_change(
        expert=expert, requester=requester, circuit='LEGACY',
        ctm=new_ctm, wg=new_wg, effective_from=date(2026, 12, 1),
        reason='Réorientation', evidence_reference='DOC-1',
    )

    with pytest.raises(ValidationError):
        decide_assignment_change(
            change=change, actor=approver, approved=False, decision_reason='',
        )
    decide_assignment_change(
        change=change, actor=approver, approved=False,
        decision_reason='Périmètre non justifié',
    )
    change.refresh_from_db()
    old.refresh_from_db()
    assert change.status == 'REJECTED'
    assert old.status == 'ACTIVE'
    assert Affectation.objects.filter(expert=expert).count() == 1


def test_console_review_and_mail_only_reach_authorized_accounts(client, django_capture_on_commit_callbacks):
    requester, expert = user_with_expert('requester-mail', email='requester@example.test')
    reviewer, _ = user_with_expert('reviewer-mail', email='reviewer@example.test')
    outsider, _ = user_with_expert('outsider-mail', email='outsider@example.test')
    group, _ = Group.objects.get_or_create(name=console_group_name())
    reviewer.groups.add(group)
    reviewer.user_permissions.add(Permission.objects.get(codename='approve_legacy_assignment'))
    old_ctm, old_wg, new_ctm, new_wg = legacy_targets()
    Affectation.objects.create(expert=expert, ctm=old_ctm, wg=old_wg,
                               effective_from=date(2026, 1, 1))

    with django_capture_on_commit_callbacks(execute=True):
        change = request_assignment_change(
            expert=expert, requester=requester, circuit='LEGACY',
            ctm=new_ctm, wg=new_wg, effective_from=date(2026, 12, 1),
            reason='Changement demandé', evidence_reference='PIECE-1',
        )
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ['reviewer@example.test']
    assert 'CTM nouvelle' in mail.outbox[0].body
    assert 'WG nouveau' in mail.outbox[0].body

    client.force_login(outsider)
    assert client.get(reverse('console:assignment_requests')).status_code == 403
    denied = client.post(reverse('console:assignment_decision', args=[change.pk]), {
        'decision': 'approve', 'decision_reference': 'DEC-1',
    })
    assert denied.status_code == 403

    client.force_login(reviewer)
    page = client.get(reverse('console:assignment_requests'))
    assert page.status_code == 200
    assert b'CTM nouvelle' in page.content
    approved = client.post(reverse('console:assignment_decision', args=[change.pk]), {
        'decision': 'approve', 'decision_reference': 'DEC-1',
    })
    assert approved.status_code == 302
    change.refresh_from_db()
    assert change.status == 'APPROVED', list(approved.wsgi_request._messages)
