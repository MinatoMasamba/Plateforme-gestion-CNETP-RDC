"""Outils de consultation exposés à l'agent e-mail, scopés à l'expéditeur.

Ces outils réutilisent le registre partagé de l'assistant IA mais portent un
scope dédié ``email``. Le « session.user » transmis est toujours l'utilisateur
expéditeur : l'agent ne voit donc que les données auxquelles l'expert a droit.
Aucun accès SQL arbitraire, aucun secret.
"""
from django.utils import timezone

from apps.ia_agent.tools import register

from .conf import support_contacts, whatsapp_link
from .services.classify import category_label, knowledge_for


def _expert(session):
    from apps.experts.models import Expert

    return (
        Expert.objects.select_related('user', 'structure', 'ctm')
        .filter(user=session.user, status='ACTIVE')
        .first()
    )


# ─── Profil ─────────────────────────────────────────────────────────────────

PROFILE_SCHEMA = {"type": "object", "properties": {}}


@register(
    'email_expert_profile',
    "Retourne le profil de l'expert expéditeur : nom, structure, spécialités, "
    "statut et sous-commission principale. Aucune donnée d'un autre expert.",
    PROFILE_SCHEMA,
    scopes=['email'],
)
def email_expert_profile(session):
    expert = _expert(session)
    if not expert:
        return {"error": "Profil expert actif introuvable."}
    return {
        "expert_id": expert.id,
        "full_name": expert.full_name,
        "structure": expert.structure.name if expert.structure else None,
        "structure_acronym": expert.structure.acronym if expert.structure else None,
        "specialties": expert.specialties or None,
        "status": expert.status,
        "ctm_principal": (
            f"CTM {expert.ctm.number} — {expert.ctm.name}" if expert.ctm else None
        ),
    }


# ─── Affectations ───────────────────────────────────────────────────────────

ASSIGNMENTS_SCHEMA = {"type": "object", "properties": {}}


@register(
    'email_my_assignments',
    "Liste les affectations de l'expert expéditeur : sous-commissions, groupes de "
    "travail et affectations CTM/WG historiques avec ses rôles.",
    ASSIGNMENTS_SCHEMA,
    scopes=['email'],
)
def email_my_assignments(session):
    expert = _expert(session)
    if not expert:
        return {"error": "Profil expert actif introuvable."}

    sc_gt = []
    try:
        from apps.governance.phoenix_models import AffectationSousCommission

        for aff in (
            AffectationSousCommission.objects
            .filter(expert=expert, status='MIGRATED')
            .select_related('sc')
        ):
            sc_gt.append({
                'sc': aff.sc.code if aff.sc else None,
                'sc_name': (aff.sc.official_name or aff.sc.name) if aff.sc else None,
                'primary': aff.is_primary,
            })
    except Exception:
        pass

    historical = []
    try:
        from apps.governance.models import Affectation

        for aff in (
            Affectation.objects.filter(expert=expert)
            .select_related('ctm', 'wg')
        ):
            historical.append({
                'ctm': f"CTM {aff.ctm.number} — {aff.ctm.name}" if aff.ctm else None,
                'wg': (
                    f"WG {aff.wg.ctm.number}.{aff.wg.number} — {aff.wg.name}"
                    if aff.wg else None
                ),
                'ctm_role': aff.ctm_role,
                'wg_role': aff.wg_role,
            })
    except Exception:
        pass

    return {"sous_commissions": sc_gt, "affectations_historiques": historical}


# ─── Réunions ───────────────────────────────────────────────────────────────

MEETINGS_SCHEMA = {
    "type": "object",
    "properties": {
        "upcoming_only": {
            "type": "boolean",
            "description": "Ne retourner que les réunions à venir (défaut : true).",
        },
    },
}


@register(
    'email_my_meetings',
    "Liste les réunions de l'expert expéditeur (à venir par défaut) avec date, "
    "type, lieu et lien autorisé.",
    MEETINGS_SCHEMA,
    scopes=['email'],
)
def email_my_meetings(session, upcoming_only=True):
    expert = _expert(session)
    if not expert:
        return {"error": "Profil expert actif introuvable."}

    from django.db.models import Q

    from apps.meetings.models import Reunion

    ctm_ids, wg_ids = set(), set()
    if expert.ctm_id:
        ctm_ids.add(expert.ctm_id)
    try:
        from apps.governance.models import Affectation

        for aff in Affectation.objects.filter(expert=expert):
            if aff.ctm_id:
                ctm_ids.add(aff.ctm_id)
            if aff.wg_id:
                wg_ids.add(aff.wg_id)
    except Exception:
        pass

    query = Q(pk__in=[])
    if ctm_ids:
        query |= Q(ctm_id__in=ctm_ids)
    if wg_ids:
        query |= Q(wg_id__in=wg_ids)
    qs = Reunion.objects.filter(query)
    if upcoming_only:
        qs = qs.filter(date__gte=timezone.now()).exclude(status='CANCELLED')
    qs = qs.order_by('date')[:10]

    return {
        "meetings": [
            {
                "id": r.id,
                "titre": r.titre,
                "type": r.get_type_display(),
                "date": r.date.isoformat(),
                "lieu": r.lieu,
                "mode": r.get_mode_display(),
                "status": r.get_status_display(),
                "lien": r.lien_reunion_virtuelle or None,
            }
            for r in qs
        ]
    }


# ─── Notifications ──────────────────────────────────────────────────────────

NOTIFICATIONS_SCHEMA = {
    "type": "object",
    "properties": {
        "limit": {"type": "integer", "description": "Nombre maximum (1-10, défaut 5)."},
    },
}


@register(
    'email_my_notifications',
    "Retourne les dernières notifications de l'expert expéditeur.",
    NOTIFICATIONS_SCHEMA,
    scopes=['email'],
)
def email_my_notifications(session, limit=5):
    try:
        limit = max(1, min(int(limit), 10))
    except (TypeError, ValueError):
        limit = 5
    notifications = (
        session.user.notifications.order_by('-created_at')[:limit]
    )
    return {
        "notifications": [
            {
                "title": n.title,
                "body": n.body[:400],
                "type": n.notification_type,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notifications
        ]
    }


# ─── Communiqués ────────────────────────────────────────────────────────────

COMMUNIQUES_SCHEMA = {
    "type": "object",
    "properties": {
        "limit": {"type": "integer", "description": "Nombre maximum (1-5, défaut 3)."},
    },
}


@register(
    'email_latest_communiques',
    "Retourne les derniers communiqués officiels envoyés ou archivés.",
    COMMUNIQUES_SCHEMA,
    scopes=['email'],
)
def email_latest_communiques(session, limit=3):
    try:
        limit = max(1, min(int(limit), 5))
    except (TypeError, ValueError):
        limit = 3
    from apps.messaging.models import CommuniqueOfficiel

    qs = (
        CommuniqueOfficiel.objects
        .filter(statut__in=['SENT', 'ARCHIVED'])
        .order_by('-numero')[:limit]
    )
    return {
        "communiques": [
            {
                "numero": c.numero_label,
                "objet": c.objet,
                "date": c.date_communique.isoformat(),
                "statut": c.get_statut_display(),
            }
            for c in qs
        ]
    }


# ─── Recherche documentaire (RAG) ───────────────────────────────────────────

SEARCH_SCHEMA = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Termes ou question à rechercher."},
        "limit": {"type": "integer", "description": "Nombre de passages (1-10, défaut 5)."},
    },
    "required": ["query"],
}


@register(
    'email_search_documents',
    "Recherche dans les documents indexés auxquels l'expert expéditeur a droit. "
    "Retourne des passages sourcés avec titre, page/section et identifiant.",
    SEARCH_SCHEMA,
    scopes=['email'],
)
def email_search_documents(session, query, limit=5):
    from apps.ia_agent.services.rag import search

    try:
        limit = max(1, min(int(limit), 10))
    except (TypeError, ValueError):
        limit = 5
    results = search(user=session.user, query=query, limit=limit)
    return {
        "query": query,
        "total": len(results),
        "results": results,
        "citation_rule": "Citer le titre et la page/section lorsque disponibles.",
    }


# ─── Support & connaissances ────────────────────────────────────────────────

SUPPORT_SCHEMA = {"type": "object", "properties": {}}


@register(
    'email_support_contacts',
    "Retourne les coordonnées professionnelles approuvées du support et un lien "
    "WhatsApp prérempli. À utiliser pour orienter vers une assistance humaine.",
    SUPPORT_SCHEMA,
    scopes=['email'],
)
def email_support_contacts(session):
    contacts = support_contacts()
    return {
        "name": contacts['name'],
        "whatsapp": contacts['whatsapp'] or None,
        "whatsapp_link": whatsapp_link(
            "Bonjour, j'ai besoin d'aide sur la plateforme CNE-ITP."
        ) or None,
        "phone": contacts['phone'] or None,
        "email": contacts['email'] or None,
        "hours": contacts['hours'] or None,
    }


HELP_SCHEMA = {
    "type": "object",
    "properties": {
        "topic": {
            "type": "string",
            "description": "Catégorie : connexion, mot_de_passe, compte, sous_commission, "
                           "navigation, camera_micro, conference, documents, notifications, "
                           "serveur, permissions, jetons_financier.",
        },
    },
    "required": ["topic"],
}


@register(
    'email_platform_help',
    "Retourne la procédure officielle de la plateforme pour une catégorie donnée "
    "(connexion, mot de passe, conférence, caméra, notifications…).",
    HELP_SCHEMA,
    scopes=['email'],
)
def email_platform_help(session, topic):
    return {
        "topic": topic,
        "label": category_label(topic),
        "procedure": knowledge_for(topic),
    }
