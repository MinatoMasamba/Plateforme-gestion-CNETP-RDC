from django.urls import path

from . import views

app_name = 'simulation'

urlpatterns = [
    path('', views.home, name='home'),
    path('historique/', views.history, name='history'),
    path('rejoindre/', views.join_team, name='join'),
    path('scenario/<int:scenario_id>/solo/', views.start_solo, name='start_solo'),
    path('scenario/<int:scenario_id>/equipe/', views.create_team, name='create_team'),
    path('session/<int:pk>/salle/', views.lobby, name='lobby'),
    path('session/<int:pk>/demarrer/', views.start, name='start'),
    path('session/<int:pk>/jouer/', views.play, name='play'),
    path('session/<int:pk>/etape/', views.submit_step, name='submit'),
    path('session/<int:pk>/terminer/', views.complete, name='complete'),
    path('session/<int:pk>/reinitialiser/', views.reset, name='reset'),
]
