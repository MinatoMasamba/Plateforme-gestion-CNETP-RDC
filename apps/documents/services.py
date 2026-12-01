"""Règles de visibilité des documents, partagées par les API et les vues web."""
from django.db.models import Q

from .models import DocumentFile


def can_view_all_documents(user):
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser or user.is_staff:
        return True
    if user.has_perm('documents.view_documentfile'):
        return True
    # Les membres de la console disposent des permissions sur tous les modèles locaux.
    from apps.dashboard.console_permissions import has_console_access

    return has_console_access(user)


def visible_documents_for(user):
    """Documents qu'un utilisateur a le droit de consulter.

    - administrateurs / console : tous ;
    - utilisateurs authentifiés : documents publics, leurs dépôts, leurs documents d'expert.
    """
    queryset = DocumentFile.objects.select_related('expert', 'uploaded_by', 'norme')
    if can_view_all_documents(user):
        return queryset
    if not user or not user.is_authenticated or not user.is_active:
        return queryset.none()
    return queryset.filter(
        Q(is_public=True) | Q(uploaded_by=user) | Q(expert__user=user)
    ).distinct()
