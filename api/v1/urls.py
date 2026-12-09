from django.urls import path, include
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .auth.views import AuthViewSet, UserListViewSet
from .experts.views import ExpertViewSet, StructureViewSet
from .documents.bridge_views import DocumentsAPIView, CollaboratorsAPIView
from .experts.registration_views import ExpertPublicRegistrationViewSet
from .governance.views import (
    CTMViewSet, WGViewSet, AffectationViewSet, RoleCTMViewSet,
    ComitePilotageViewSet, ExpertAssignmentChangeViewSet,
)
from .hierarchy.views import (
    ExecutiveLevelViewSet, SteeringCommitteeViewSet, TechnicalCellViewSet,
    OriginStructureViewSet, HierarchyViewSet
)
from .norms.views import NormeViewSet, NormeVersionViewSet, ChangementVersionViewSet
from .amendments.views import AmendementViewSet, VoteViewSet, ResultatVoteViewSet
from .meetings.views import ReunionViewSet, PresenceViewSet, ProcessusVerbauxViewSet, ReunionVoteViewSet
from .st_ged_views import STGEDViewSet, STGEDDocumentView
from .st_legal_views import STLegalViewSet
from .meetings.webhook import livekit_webhook
from .payments.views import CotisationViewSet, PaiementViewSet, JetonPresenceViewSet
from .mobile.views import (
    MobileAuthViewSet, PushTokenViewSet, NotificationPreferenceViewSet,
    NotificationViewSet, MobileProfileViewSet, MobilePublicViewSet
)
from .mobile.ctc_views import MobileCTCViewSet
from .mobile.pilotage_views import MobilePilotageViewSet
from .mobile.diagnostics import ClientDiagnosticView
from .validation.views import LegisticReviewViewSet
from .documents.views import DocumentFileViewSet
from .public.views import PublicAmendementViewSet
from .messaging.views import MessageViewSet
from .messaging.dispatch_views import InstitutionalDispatchViewSet
from .sidebar.views import (
    UserProfileViewSet, WorkingGroupSidebarViewSet, ExpertSidebarViewSet,
    TaskDetailViewSet, DocumentSidebarViewSet, MeetingSidebarViewSet,
    BudgetSidebarViewSet, DocumentHistoryViewSet, DashboardKPIsViewSet,
    ExpertActionsViewSet, ActivityCounterViewSet
)
from .ia_agent.views import AgentSessionViewSet, AgentArtifactViewSet

from .st_views import STBackendViewSet
from .st_admin_views import STReceptionViewSet, STPVViewSet
from .st_report_views import STReportViewSet
from .st_notification_views import STNotificationViewSet

# Créer le router et enregistrer les viewsets
router = DefaultRouter()
router.register(r'communications', InstitutionalDispatchViewSet, basename='institutional-dispatch')
router.register(r'st/receptions', STReceptionViewSet, basename='st-receptions')
router.register(r'st/pv', STPVViewSet, basename='st-pv')
router.register(r'st/records', STBackendViewSet, basename='st-backend')
router.register(r'st/reports', STReportViewSet, basename='st-reports')
router.register(r'st/notifications', STNotificationViewSet, basename='st-notifications')

# Auth routes
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserListViewSet, basename='users')
router.register(r'profile', UserProfileViewSet, basename='user-profile')

# Experts routes
router.register(r'structures', StructureViewSet, basename='structures')
router.register(r'experts', ExpertViewSet, basename='experts')
router.register(r'expert-registration', ExpertPublicRegistrationViewSet, basename='expert-registration')

# Governance routes
router.register(r'ctm', CTMViewSet, basename='ctm')
router.register(r'wg', WGViewSet, basename='wg')
router.register(r'affectations', AffectationViewSet, basename='affectations')
router.register(
    r'assignment-changes', ExpertAssignmentChangeViewSet,
    basename='assignment-changes',
)
router.register(r'roles-ctm', RoleCTMViewSet, basename='roles-ctm')
router.register(r'comite-pilotage', ComitePilotageViewSet, basename='comite-pilotage')

# Hierarchy routes
router.register(r'hierarchy/executive-level', ExecutiveLevelViewSet, basename='executive-level')
router.register(r'hierarchy/steering-committee', SteeringCommitteeViewSet, basename='steering-committee')
router.register(r'hierarchy/technical-cell', TechnicalCellViewSet, basename='technical-cell')
router.register(r'hierarchy/origin-structures', OriginStructureViewSet, basename='origin-structures')
router.register(r'hierarchy', HierarchyViewSet, basename='hierarchy')

# Norms routes
router.register(r'norms', NormeViewSet, basename='norms')
router.register(r'norm-versions', NormeVersionViewSet, basename='norm-versions')
router.register(r'norm-changes', ChangementVersionViewSet, basename='norm-changes')

# Amendments routes
router.register(r'amendments', AmendementViewSet, basename='amendments')
router.register(r'votes', VoteViewSet, basename='votes')
router.register(r'vote-results', ResultatVoteViewSet, basename='vote-results')

# Meetings routes
router.register(r'reunions', ReunionViewSet, basename='reunions')
router.register(r'presences', PresenceViewSet, basename='presences')
router.register(r'reunion-votes', ReunionVoteViewSet, basename='reunion-votes')
router.register(r'pv', ProcessusVerbauxViewSet, basename='pv')
router.register(r'st/ged', STGEDViewSet, basename='st-ged')
router.register(r'st/legal', STLegalViewSet, basename='st-legal')

# Payments routes
router.register(r'cotisations', CotisationViewSet, basename='cotisations')
router.register(r'paiements', PaiementViewSet, basename='paiements')
router.register(r'jetons', JetonPresenceViewSet, basename='jetons')

# Validation routes (Legistic review)
router.register(r'legistic-reviews', LegisticReviewViewSet, basename='legistic-reviews')

# Documents routes (upload / gestion experts)
router.register(r'documents', DocumentFileViewSet, basename='documents')
router.register(r'documents-bridge', DocumentsAPIView, basename='documents-bridge')
router.register(r'collaborators', CollaboratorsAPIView, basename='collaborators')

# Messaging routes
router.register(r'messages', MessageViewSet, basename='messages')

# Public amendments routes
router.register(r'public-amendments', PublicAmendementViewSet, basename='public-amendments')

# Agent IA routes
router.register(r'ia-agent/sessions', AgentSessionViewSet, basename='ia-agent-sessions')
router.register(r'ia-agent/artifacts', AgentArtifactViewSet, basename='ia-agent-artifacts')

# SIDEBAR API ROUTES (Cahier des Charges Co-Gouvernance)
router.register(r'working-groups', WorkingGroupSidebarViewSet, basename='working-groups-sidebar')
router.register(r'sidebar/experts', ExpertSidebarViewSet, basename='experts-sidebar')
router.register(r'sidebar/documents', DocumentSidebarViewSet, basename='documents-sidebar')
router.register(r'sidebar/meetings', MeetingSidebarViewSet, basename='meetings-sidebar')
router.register(r'sidebar/budgets', BudgetSidebarViewSet, basename='budgets-sidebar')
router.register(r'dashboard/kpis', DashboardKPIsViewSet, basename='dashboard-kpis')
router.register(r'activity', ActivityCounterViewSet, basename='activity')
router.register(r'tasks', TaskDetailViewSet, basename='tasks-sidebar')
router.register(r'document-history', DocumentHistoryViewSet, basename='document-history')
router.register(r'expert-actions', ExpertActionsViewSet, basename='expert-actions')

# Mobile routes (v2 API)
from .mobile.expert_views import MobileExpertMeetingsViewSet, MobileExpertResourcesViewSet, MobileExpertActivityViewSet
router.register(r'mobile/expert/activity', MobileExpertActivityViewSet, basename='mobile-expert-activity')
router.register(r'mobile/expert/meetings', MobileExpertMeetingsViewSet, basename='mobile-expert-meetings')
router.register(r'mobile/expert/norms', MobileExpertResourcesViewSet, basename='mobile-expert-resources')
router.register(r'mobile/auth', MobileAuthViewSet, basename='mobile-auth')
router.register(r'mobile/push-tokens', PushTokenViewSet, basename='push-tokens')
router.register(r'mobile/notification-preferences', NotificationPreferenceViewSet, basename='notification-preferences')
router.register(r'mobile/notifications', NotificationViewSet, basename='notifications')
router.register(r'mobile/profile', MobileProfileViewSet, basename='mobile-profile')
router.register(r'mobile/public', MobilePublicViewSet, basename='mobile-public')
router.register(r'mobile/ctc', MobileCTCViewSet, basename='mobile-ctc')
router.register(r'mobile/pilotage', MobilePilotageViewSet, basename='mobile-pilotage')

urlpatterns = [
    path('mobile/diagnostics/', ClientDiagnosticView.as_view(), name='mobile-diagnostics'),
    path('st/ged-documents/<int:pk>/', STGEDDocumentView.as_view(), name='st-ged-document'),
    # Webhook LiveKit (signature vérifiée, pas de session/CSRF)
    path('meetings/livekit/webhook/', livekit_webhook, name='livekit-webhook'),

    # Routes principales
    path('', include(router.urls)),

    # Documentation API
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
