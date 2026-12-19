from django.urls import path

from apps.messaging import communication_views as communications

from . import console_views as views
from .conference_views import conferences
from .temporary_sc_views import temporary_sc, temporary_sc_archive

app_name = 'console'

urlpatterns = [
    path('sc-temporaires/', temporary_sc, name='temporary_sc'),
    path('sc-temporaires/<int:pk>/archive/', temporary_sc_archive, name='temporary_sc_archive'),
    path('conferences/', conferences, name='conferences'),
    path('', views.home, name='home'),
    path('affectations/', views.assignment_requests, name='assignment_requests'),
    path('affectations/<int:pk>/decision/', views.assignment_decision, name='assignment_decision'),
    path('telechargements/', views.downloads, name='downloads'),
    path('modeles/', views.models_index, name='models'),
    path(
        'modeles/<str:app_label>/<str:model_name>/creer/',
        views.model_create,
        name='model_create',
    ),
    path(
        'modeles/<str:app_label>/<str:model_name>/<str:pk>/modifier/',
        views.model_edit,
        name='model_edit',
    ),
    path(
        'modeles/<str:app_label>/<str:model_name>/<str:pk>/supprimer/',
        views.model_delete,
        name='model_delete',
    ),
    path(
        'modeles/<str:app_label>/<str:model_name>/<str:pk>/',
        views.model_detail,
        name='model_detail',
    ),
    path(
        'modeles/<str:app_label>/<str:model_name>/',
        views.model_list,
        name='model_list',
    ),
    path('communications/', communications.communication_home, name='communications'),
    path('communications/nouvelle/', communications.communication_create, name='communication_create'),
    path('communications/archives/', communications.communication_archive, name='communication_archive'),
    path('communications/archives/export/', communications.communication_archive_export, name='communication_archive_export'),
    path('communications/<uuid:reference>/', communications.communication_detail, name='communication_detail'),
    path('communications/<uuid:reference>/modifier/', communications.communication_edit, name='communication_edit'),
    path('communications/<uuid:reference>/destinataires/', communications.communication_audience, name='communication_audience'),
    path('communications/<uuid:reference>/pieces-jointes/', communications.communication_attachments, name='communication_attachments'),
    path('communications/<uuid:reference>/apercu/', communications.communication_preview, name='communication_preview'),
    path('communications/<uuid:reference>/pieces-jointes/<int:pk>/', communications.communication_attachment_download, name='communication_attachment_download'),
    path('communications/<uuid:reference>/pieces-jointes/<int:pk>/supprimer/', communications.communication_attachment_delete, name='communication_attachment_delete'),
    path('communications/<uuid:reference>/recalculer/', communications.communication_recalculate, name='communication_recalculate'),
    path('communications/<uuid:reference>/soumettre/', communications.communication_submit, name='communication_submit'),
    path('communications/<uuid:reference>/approuver/', communications.communication_approve, name='communication_approve'),
    path('communications/<uuid:reference>/rejeter/', communications.communication_reject, name='communication_reject'),
    path('communications/<uuid:reference>/test/', communications.communication_test, name='communication_test'),
    path('communications/<uuid:reference>/envoyer/', communications.communication_send, name='communication_send'),
    path('communications/<uuid:reference>/relancer/', communications.communication_retry, name='communication_retry'),
    path('communications/<uuid:reference>/supprimer/', communications.communication_delete, name='communication_delete'),
    path('experts/activite/', views.expert_activity, name='expert_activity'),
    path('normes/lectures/', views.norm_readers, name='norm_readers'),
    path('utilisateurs/', views.users, name='users'),
    path('utilisateurs/creer/', views.user_create, name='user_create'),
    path('utilisateurs/<int:pk>/', views.user_detail, name='user_detail'),
    path('utilisateurs/<int:pk>/modifier/', views.user_edit, name='user_edit'),
    path('utilisateurs/<int:pk>/mot-de-passe/', views.user_password, name='user_password'),
    path('utilisateurs/<int:pk>/desactiver/', views.user_deactivate, name='user_deactivate'),
    path('utilisateurs/<int:pk>/reactiver/', views.user_reactivate, name='user_reactivate'),
    path('journal/', views.audit, name='audit'),
]
