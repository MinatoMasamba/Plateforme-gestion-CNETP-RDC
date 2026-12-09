from . import group_workspace_views
from .st_report_views import report_workspace
from django.urls import path
from django.views.generic import RedirectView
from .supervision_views import PilotageNormeHistoryView, PilotageActivityHistoryView
from .organisation_views import PhoenixOrganisationView, PhoenixMappingView
from .expert_organisation_views import ExpertOrganisationUpdateView, ExpertSubcommissionView
from .profile_update_views import (
    ExpertAffectationUpdateView,
    ExpertProfileUpdateNoticeView,
    ExpertProfileUpdateView,
)
from .phoenix_views import (PhoenixManagementView, PhoenixConfigurationView, PhoenixActivationView,
    PhoenixWorkspaceView, PhoenixDossierCreateView, PhoenixDossierView, PhoenixPieceDownloadView,
    PhoenixExportView, PhoenixMappingDecisionView)
from .views import (AboutView, App, ContactView, ExpertLoginView, HomeView,
                    ExpertRegistrationView, User_RegistrationView, UserLoginView,
                    wg_redirect, service_worker_view, app_manifest_view, app_service_worker_view,
                    password_reset_request, password_reset_confirm, ExpertProfileView)
from .pilotage_views import (
    PilotageDashboardView,
    PilotagePermissionRequestView,
    PilotageApproveRequestView,
    PilotageAcknowledgeReceptionView,
    PilotageCadrageActionView,
    PilotageDirectoireAppView,
    PilotageConseillersAppView,
    PilotageATFAppView,
    PilotageCTMDetailView,
    PilotageNormeCommentView,
    PilotageExpertAccessView,
    PilotageExpertStatusActionView,
    PilotageAffectationExcludeView,
    PilotagePlatformFreezeToggleView,
    pilotage_context_api,
)
from .ctc_views import (
    CTCDashboardView,
    CTCOperationalRequestView,
    CTCApproveRequestView,
    CTCMethodologyActionView,
    CTCReviewActionView,
    CTCReceptionActionView,
    CTCConsolidationActionView,
    CTCValidationActionView,
    CTCIndustrialActionView,
    CTCTransmitPilotageView,
    CTCNormeReadView,
    ctc_norme_qr_view,
    CTCCtmDetailView,
    ctc_context_api,
    ctc_instruction_create,
    ctc_copil_rapport,
)
from .ctc_settings_views import CTCNotificationSettingsView, CTCBackupView, CTCDriveSettingsView
from .ctc_expert_views import expert_detail as ctc_expert_detail, expert_cv as ctc_expert_cv
from apps.ia_agent.views_web import PilotageIAConsoleView, RAGSourceDownloadView, RAGSourceView
from .activity_views import (
    ActivityDashboardView, ActivityCurrentSubcommissionView,
    ActivityGroupView, ActivityCurrentGroupView, ActivityNormView, ActivityExpertView,
    MyActivityDataView, activity_heartbeat, activity_task_transition,
    activity_task_configure, declare_off_platform_work, declare_absence,
    create_activity_dispute, answer_activity_alert,
    activity_metric_sources,
    activity_tasks_bulk_configure, review_activity_declaration, review_activity_dispute,
)
from .production_views import InstructionDashboardView, instruction_create, demande_transition
from .meeting_room_views import meeting_details, meeting_list, salle_reunion
from . import conference_views
from .pilotage_profile_views import pilotage_profile
from .president_sc_views import president_sc_page, president_sc_data
from .conseiller_views import conseiller_dashboard, ctc_observation
from .conseiller_spaces_views import conseiller_space_avis, conseiller_spaces
from .conseiller_analysis_views import (
    analysis_list, analysis_create, analysis_detail, analysis_transition, analysis_piece,
)
from .president_sc_views import president_sc_observation_page, president_sc_observation_data
from . import appstore_views
from apps.documents import views as document_views

app_name = 'web'

urlpatterns = [
    # ─── App Store CNE-ITP ───────────────────────────────────────────────────
    path('app-store/', appstore_views.catalog, name='appstore_catalog'),
    path('app-store/annonces/', appstore_views.announcements, name='appstore_announcements'),
    path('app-store/apps/<slug:slug>/', appstore_views.app_detail, name='appstore_detail'),
    path('app-store/telecharger/<int:file_id>/', appstore_views.download_release, name='appstore_download'),
    path('documents/telecharger/<int:pk>/', document_views.download_document, name='document_download'),
    path('app-store/administration/', appstore_views.admin_home, name='appstore_admin_home'),
    path('app-store/administration/applications/nouvelle/', appstore_views.admin_app_edit, name='appstore_admin_app_new'),
    path('app-store/administration/applications/<int:pk>/', appstore_views.admin_app_edit, name='appstore_admin_app'),
    path('app-store/administration/applications/<int:pk>/retirer/', appstore_views.admin_app_withdraw, name='appstore_admin_app_withdraw'),
    path('app-store/administration/applications/<int:pk>/captures/', appstore_views.admin_screenshot_add, name='appstore_admin_screenshot_add'),
    path('app-store/administration/applications/<int:pk>/captures/<int:shot_id>/supprimer/', appstore_views.admin_screenshot_delete, name='appstore_admin_screenshot_delete'),
    path('app-store/administration/applications/<int:app_id>/versions/nouvelle/', appstore_views.admin_version_edit, name='appstore_admin_version_new'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:pk>/', appstore_views.admin_version_edit, name='appstore_admin_version'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:pk>/publier/', appstore_views.admin_version_publish, name='appstore_admin_version_publish'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:pk>/retirer/', appstore_views.admin_version_withdraw, name='appstore_admin_version_withdraw'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:pk>/recommander/', appstore_views.admin_set_recommended, name='appstore_admin_set_recommended'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:version_id>/fichiers/', appstore_views.admin_file_upload, name='appstore_admin_file_upload'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:version_id>/fichiers/<int:file_id>/approuver/', appstore_views.admin_file_approve, name='appstore_admin_file_approve'),
    path('app-store/administration/applications/<int:app_id>/versions/<int:version_id>/fichiers/<int:file_id>/rejeter/', appstore_views.admin_file_reject, name='appstore_admin_file_reject'),
    path('app-store/administration/categories/', appstore_views.admin_categories, name='appstore_admin_categories'),
    path('app-store/administration/categories/<int:pk>/', appstore_views.admin_category_edit, name='appstore_admin_category_edit'),
    path('app-store/administration/annonces/', appstore_views.admin_announcements, name='appstore_admin_announcements'),
    path('app-store/administration/annonces/<int:pk>/', appstore_views.admin_announcement_edit, name='appstore_admin_announcement_edit'),
    path('app-store/administration/annonces/<int:pk>/publier/', appstore_views.admin_announcement_publish, name='appstore_admin_announcement_publish'),
    path('app-store/administration/annonces/<int:pk>/archiver/', appstore_views.admin_announcement_archive, name='appstore_admin_announcement_archive'),
    path('app-store/administration/statistiques/', appstore_views.admin_stats, name='appstore_admin_stats'),
    path('pilotage/profil/', pilotage_profile, name='pilotage_profile'),
    path('pilotage/organisation/gestion/', PhoenixManagementView.as_view(), name='phoenix_management'),
    path('pilotage/organisation/configuration/<str:kind>/', PhoenixConfigurationView.as_view(), name='phoenix_config_create'),
    path('pilotage/organisation/configuration/<str:kind>/<int:pk>/', PhoenixConfigurationView.as_view(), name='phoenix_config_edit'),
    path('pilotage/organisation/mise-en-service/', PhoenixActivationView.as_view(), name='phoenix_activation'),
    path('pilotage/organisation/correspondance/<str:kind>/<int:pk>/decision/', PhoenixMappingDecisionView.as_view(), name='phoenix_mapping_decision'),
    path('pilotage/organisation/dossiers/', PhoenixWorkspaceView.as_view(), name='phoenix_workspace'),
    path('pilotage/organisation/dossiers/nouveau/', PhoenixDossierCreateView.as_view(), name='phoenix_dossier_create'),
    path('pilotage/organisation/dossiers/<int:pk>/', PhoenixDossierView.as_view(), name='phoenix_dossier'),
    path('pilotage/organisation/pieces/<int:pk>/', PhoenixPieceDownloadView.as_view(), name='phoenix_piece_download'),
    path('pilotage/organisation/dossiers/export/', PhoenixExportView.as_view(), name='phoenix_export'),
    path('pilotage/organisation/dossiers/<int:pk>/export/', PhoenixExportView.as_view(), name='phoenix_dossier_export'),
    path('phoenix/', PhoenixWorkspaceView.as_view()),
    # Alias protégés conservés pour les liens signés et téléchargements anciens.
    # Les liens émis par l'interface utilisent tous les chemins canoniques ci-dessus.
    path('phoenix/nouveau/', PhoenixDossierCreateView.as_view()),
    path('phoenix/dossiers/<int:pk>/', PhoenixDossierView.as_view()),
    path('phoenix/pieces/<int:pk>/', PhoenixPieceDownloadView.as_view()),
    path('phoenix/export/', PhoenixExportView.as_view()),
    path('phoenix/dossiers/<int:pk>/export/', PhoenixExportView.as_view()),
    path('pilotage/organisation/', PhoenixOrganisationView.as_view(), name='phoenix_organisation'),
    path('pilotage/organisation/correspondance/<str:kind>/<int:pk>/', PhoenixMappingView.as_view(), name='phoenix_mapping'),
    # ========== Pages Principales ==========
    path('', HomeView.as_view(), name='home'),
    path('sw.js', service_worker_view, name='service_worker'),
    path('app/', App.as_view(), name='app'),
    path('conferences/', conference_views.centre, name='conference_centre'),
    path('conferences/<int:pk>/', conference_views.room, name='conference_room'),
    path('conferences/<int:pk>/documents/<uuid:document_id>/', conference_views.document, name='conference_document'),
    path('conferences/<int:pk>/actions/', conference_views.api, name='conference_api'),
    path('conferences/<int:pk>/enregistrements/<int:recording_id>/', conference_views.recording, name='conference_recording'),
    path('app/salle/<int:pk>/', salle_reunion, name='meeting_room'),
    # Liens de convocation envoyés par email aux experts.
    path('meeting/', meeting_list, name='meeting_list'),
    path('meeting/<int:pk>/', meeting_details, name='meeting_details'),
    # Alias des anciens liens « /meetings/<id>/ » déjà envoyés.
    path('meetings/', meeting_list, name='meeting_list_legacy'),
    path('meetings/<int:pk>/', meeting_details, name='meeting_details_legacy'),
    path('app/manifest.json', app_manifest_view, name='app_manifest'),
    path('app/sw.js', app_service_worker_view, name='app_service_worker'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('inscription-simple/', User_RegistrationView.as_view(), name='user_registration'),
    path('inscription-expert/', ExpertRegistrationView.as_view(), name='expert_registration'),
    path('inscription-expert', ExpertRegistrationView.as_view(), name='expert_registration-no-slash'),
    path('se-connecter/', ExpertLoginView.as_view(), name='expert_login'),
    path('se-connecter/', ExpertLoginView.as_view(), name='expert_login-no-slash'),
    path('se-connecter-user/', UserLoginView.as_view(), name='user_login'),
    # Réinitialisation mot de passe
    path('mot-de-passe-oublie/demander/', password_reset_request, name='password_reset_request'),
    path('mot-de-passe-oublie/reinitialiser/', password_reset_confirm, name='password_reset_confirm'),
    # Redirections depuis les liens email vers l'application
    path('wgs/<int:pk>/travail/', group_workspace_views.workspace, name='group_workspace'),
    path('group-documents/<int:pk>/download/', group_workspace_views.download, name='group_document_download'),
    path('wgs/', wg_redirect, name='wg_redirect_index'),
    path('wgs/<int:wg_id>/', wg_redirect, name='wg_redirect'),

    # ─── Comité de Pilotage Élargi ───────────────────────────────────────────
    path('pilotage/', PilotageDashboardView.as_view(), name='pilotage_dashboard'),
    path('pilotage/conseiller/', conseiller_dashboard, name='conseiller_dashboard'),
    path('pilotage/conseiller/espaces/', conseiller_spaces, name='conseiller_spaces'),
    path('pilotage/conseiller/espaces/avis/', conseiller_space_avis, name='conseiller_space_avis'),
    path('pilotage/conseiller/ctc/', ctc_observation, name='conseiller_ctc_observation'),
    path('pilotage/conseiller/sc/', president_sc_observation_page, name='conseiller_sc_observation'),
    path('pilotage/conseiller/sc/donnees/', president_sc_observation_data, name='conseiller_sc_observation_data'),
    path('pilotage/analyses/', analysis_list, name='conseiller_analysis_list'),
    path('pilotage/analyses/creer/', analysis_create, name='conseiller_analysis_create'),
    path('pilotage/analyses/<int:pk>/', analysis_detail, name='conseiller_analysis_detail'),
    path('pilotage/analyses/<int:pk>/transition/', analysis_transition, name='conseiller_analysis_transition'),
    path('pilotage/analyses/pieces/<int:pk>/', analysis_piece, name='conseiller_analysis_piece'),
    path('pilotage/demande-permission/', PilotagePermissionRequestView.as_view(), name='pilotage_permission_request'),
    path('pilotage/approuver-demande/<int:pk>/', PilotageApproveRequestView.as_view(), name='pilotage_approve_request'),
    path('pilotage/processus/<int:pk>/receptionner/', PilotageAcknowledgeReceptionView.as_view(), name='pilotage_acknowledge_reception'),
    path('pilotage/cadrage/<int:pk>/action/', PilotageCadrageActionView.as_view(), name='pilotage_cadrage_action'),
    path('pilotage/bureau-directoire/', PilotageDirectoireAppView.as_view(), name='pilotage_directoire_app'),
    path('pilotage/conseillers/', PilotageConseillersAppView.as_view(), name='pilotage_conseillers_app'),
    path('pilotage/atf/', PilotageATFAppView.as_view(), name='pilotage_atf_app'),
    path('pilotage/ctm/<int:number>/', PilotageCTMDetailView.as_view(), name='pilotage_ctm_detail'),
    path('pilotage/activites/', ActivityDashboardView.as_view(), name='activity_dashboard'),
    path('pilotage/presidence-sc/', president_sc_page, name='president_sc'),
    path('pilotage/presidence-sc/donnees/', president_sc_data, name='president_sc_data'),
    path('pilotage/sous-commissions/courantes/<int:pk>/activite/', ActivityCurrentSubcommissionView.as_view(), name='activity_current_subcommission'),
    path('pilotage/groupes-travail/<int:pk>/activite/', ActivityGroupView.as_view(), name='activity_group'),
    path('pilotage/groupes-travail/courants/<int:pk>/activite/', ActivityCurrentGroupView.as_view(), name='activity_current_group'),
    path('pilotage/normes/<int:pk>/activite/', ActivityNormView.as_view(), name='activity_norm'),
    path('pilotage/experts/<int:pk>/activite/', ActivityExpertView.as_view(), name='activity_expert'),
    path('pilotage/activite/taches/<int:pk>/transition/', activity_task_transition, name='activity_task_transition'),
    path('pilotage/activite/taches/<int:pk>/configuration/', activity_task_configure, name='activity_task_configure'),
    path('pilotage/activite/taches/configuration-groupee/', activity_tasks_bulk_configure, name='activity_tasks_bulk_configure'),
    path('pilotage/activite/alertes/<int:pk>/reponse/', answer_activity_alert, name='activity_alert_answer'),
    path('pilotage/activite/declarations/<str:kind>/<int:pk>/decision/', review_activity_declaration, name='review_activity_declaration'),
    path('pilotage/activite/contestations/<int:pk>/decision/', review_activity_dispute, name='review_activity_dispute'),
    path('pilotage/activite/sources/', activity_metric_sources, name='activity_metric_sources'),
    path('pilotage/norme/<int:pk>/historique/', PilotageNormeHistoryView.as_view(), name='pilotage_norme_history'),
    path('pilotage/activite/<int:pk>/historique/', PilotageActivityHistoryView.as_view(), name='pilotage_activity_history'),
    path('pilotage/norme/<int:pk>/commenter/', PilotageNormeCommentView.as_view(), name='pilotage_norme_comment'),
    path('pilotage/gestion-acces/', PilotageExpertAccessView.as_view(), name='pilotage_expert_access'),
    path('pilotage/gestion-acces/expert/<int:pk>/statut/', PilotageExpertStatusActionView.as_view(), name='pilotage_expert_status_action'),
    path('pilotage/gestion-acces/affectation/<int:pk>/exclure/', PilotageAffectationExcludeView.as_view(), name='pilotage_affectation_exclude'),
    path('pilotage/plateforme/verrouillage/', PilotagePlatformFreezeToggleView.as_view(), name='pilotage_platform_freeze_toggle'),
    path('pilotage/ia-agent/', PilotageIAConsoleView.as_view(), name='pilotage_ia_console'),
    path('assistant/source/<int:pk>/', RAGSourceView.as_view(), name='ia_rag_source'),
    path('assistant/source/<int:pk>/download/', RAGSourceDownloadView.as_view(), name='ia_rag_source_download'),
    path('api/pilotage/contexte/', pilotage_context_api, name='pilotage_context_api'),

    # ─── Module Production : instructions / actions / signalements ───────────
    path('instructions/', InstructionDashboardView.as_view(), name='instructions'),
    path('instructions/creer/', instruction_create, name='instruction_create'),
    path('instructions/<int:pk>/transition/', demande_transition, name='demande_transition'),

    # ─── Cellule Technique de Coordination ───────────────────────────────────
    path('ctc/', CTCDashboardView.as_view(), name='ctc_dashboard'),
    path('ctc/espace/<slug:view>/', CTCDashboardView.as_view(), name='ctc_space'),
    path('ctc/rapports/travail/', report_workspace, name='ctc_reports'),
    path('ctc/experts/', CTCDashboardView.as_view(), name='ctc_experts'),
    path('ctc/experts/<int:pk>/fiche/', ctc_expert_detail, name='ctc_expert_detail'),
    path('ctc/experts/<int:pk>/cv/', ctc_expert_cv, name='ctc_expert_cv'),
    path('ctc/parametres/notifications/', CTCNotificationSettingsView.as_view(), name='ctc_notification_settings'),
    path('ctc/parametres/sauvegarde/', CTCBackupView.as_view(), name='ctc_backup'),
    path('ctc/parametres/drive/', CTCDriveSettingsView.as_view(), name='ctc_drive_settings'),
    path('ctc/demande-operationnelle/', CTCOperationalRequestView.as_view(), name='ctc_operational_request'),
    path('ctc/approuver-demande/<int:pk>/', CTCApproveRequestView.as_view(), name='ctc_approve_request'),
    path('ctc/methodologie/<int:pk>/', CTCMethodologyActionView.as_view(), name='ctc_methodology_action'),
    path('ctc/revue/<str:review_type>/<int:pk>/', CTCReviewActionView.as_view(), name='ctc_review_action'),
    path('ctc/dossiers/<int:pk>/reception/', CTCReceptionActionView.as_view(), name='ctc_reception_action'),
    path('ctc/dossiers/<int:pk>/consolidation/', CTCConsolidationActionView.as_view(), name='ctc_consolidation_action'),
    path('ctc/dossiers/<int:pk>/validation/', CTCValidationActionView.as_view(), name='ctc_validation_action'),
    path('ctc/consultation-industrielle/<int:pk>/', CTCIndustrialActionView.as_view(), name='ctc_industrial_action'),
    path('ctc/dossiers/<int:pk>/transmettre-pilotage/', CTCTransmitPilotageView.as_view(), name='ctc_transmit_pilotage'),
    path('ctc/norme/<int:pk>/lecture/', CTCNormeReadView.as_view(), name='ctc_norme_read'),
    path('ctc/norme/<int:pk>/qr/', ctc_norme_qr_view, name='ctc_norme_qr'),
    path('ctc/ctm/<int:number>/', CTCCtmDetailView.as_view(), name='ctc_ctm_detail'),
    path('ctc/instructions/creer/', ctc_instruction_create, name='ctc_instruction_create'),
    path('ctc/copil/rapport/', ctc_copil_rapport, name='ctc_copil_rapport'),
    path('ctc/copil/rapport/<int:pk>/', ctc_copil_rapport, name='ctc_copil_rapport_detail'),
    path('api/ctc/contexte/', ctc_context_api, name='ctc_context_api'),
    path('api/activite/presence/', activity_heartbeat, name='activity_heartbeat'),
    path('profil/', ExpertProfileView.as_view(), name='expert_profile'),
    path('mise-a-jour-profil/', ExpertProfileUpdateNoticeView.as_view(), name='expert_profile_update_notice'),
    path('mise-a-jour-profil/formulaire/', ExpertProfileUpdateView.as_view(), name='expert_profile_update'),
    path('profil/actualiser-cv/', ExpertOrganisationUpdateView.as_view(), name='expert_organisation_update'),
    path('profil/affectation/', ExpertAffectationUpdateView.as_view(), name='expert_profile_affectation_update'),
    path('profil/sous-commissions/<int:pk>/', ExpertSubcommissionView.as_view(), name='expert_subcommission'),
    path('profil/mes-donnees-activite/', MyActivityDataView.as_view(), name='my_activity_data'),
    path('profil/mes-donnees-activite/travail-declare/', declare_off_platform_work, name='declare_off_platform_work'),
    path('profil/mes-donnees-activite/absence/', declare_absence, name='declare_activity_absence'),
    path('profil/mes-donnees-activite/contestation/', create_activity_dispute, name='create_activity_dispute'),
]
