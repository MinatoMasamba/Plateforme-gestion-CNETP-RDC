"""Classification déterministe des demandes et base de connaissances statique.

La classification ne dépend pas du LLM : elle sert au routage, aux seuils de
confiance et aux règles de validation humaine (catégories sensibles).
"""
import unicodedata


def _norm(value):
    value = unicodedata.normalize('NFD', str(value or '').casefold())
    return ''.join(ch for ch in value if unicodedata.category(ch) != 'Mn')


CATEGORY_LOGIN = 'connexion'
CATEGORY_PASSWORD = 'mot_de_passe'
CATEGORY_ACCOUNT = 'compte'
CATEGORY_SC = 'sous_commission'
CATEGORY_NAVIGATION = 'navigation'
CATEGORY_MEDIA = 'camera_micro'
CATEGORY_CONFERENCE = 'conference'
CATEGORY_DOCUMENTS = 'documents'
CATEGORY_NOTIFICATIONS = 'notifications'
CATEGORY_SERVER = 'serveur'
CATEGORY_PERMISSIONS = 'permissions'
CATEGORY_FINANCIAL = 'jetons_financier'
CATEGORY_OTHER = 'autre'

CATEGORY_LABELS = {
    CATEGORY_LOGIN: "Connexion impossible",
    CATEGORY_PASSWORD: "Mot de passe oublié",
    CATEGORY_ACCOUNT: "Compte non reconnu",
    CATEGORY_SC: "Sous-commission / groupe de travail",
    CATEGORY_NAVIGATION: "Difficulté de navigation",
    CATEGORY_MEDIA: "Caméra ou microphone",
    CATEGORY_CONFERENCE: "Conférence / réunion",
    CATEGORY_DOCUMENTS: "Documents indisponibles",
    CATEGORY_NOTIFICATIONS: "Notifications non reçues",
    CATEGORY_SERVER: "Erreur serveur",
    CATEGORY_PERMISSIONS: "Permissions",
    CATEGORY_FINANCIAL: "Jetons de présence / contestation financière",
    CATEGORY_OTHER: "Autre demande",
}

# Catégories qui exigent toujours une validation humaine (jamais d'envoi AUTO).
SENSITIVE_CATEGORIES = {CATEGORY_FINANCIAL}

_KEYWORDS = {
    CATEGORY_PASSWORD: (
        'mot de passe', 'password', 'oublie', 'reinitialis', 'reset', 'code de reinitialisation',
    ),
    CATEGORY_LOGIN: (
        'connexion', 'connecter', 'login', 'identifiant', 'je ne peux pas me connecter',
        'impossible de me connecter', 'acces refuse',
    ),
    CATEGORY_ACCOUNT: (
        'compte', 'non reconnu', 'pas reconnu', 'suspendu', 'desactive', 'email inconnu',
    ),
    CATEGORY_SC: (
        'sous-commission', 'sous commission', 'groupe de travail', 'affectation', 'ctm', 'wg',
        'sc ', 'gt ',
    ),
    CATEGORY_NAVIGATION: (
        'navigation', 'page blanche', 'menu', 'interface', 'je ne trouve pas', 'ou cliquer',
    ),
    CATEGORY_MEDIA: (
        'camera', 'webcam', 'micro', 'microphone', 'son', 'audio', 'video',
    ),
    CATEGORY_CONFERENCE: (
        'conference', 'reunion', 'rejoindre', 'visioconference', 'salle', 'lien de reunion',
    ),
    CATEGORY_DOCUMENTS: (
        'document', 'pdf', 'telecharger', 'fichier', 'piece jointe', 'indisponible',
    ),
    CATEGORY_NOTIFICATIONS: (
        'notification', 'notifications', 'alerte', 'je ne recois pas', 'email non recu',
    ),
    CATEGORY_SERVER: (
        'serveur', 'erreur 500', 'erreur 502', 'erreur 503', 'indisponible', 'panne',
        'ne fonctionne pas', 'bug',
    ),
    CATEGORY_PERMISSIONS: (
        'permission', 'droit', 'acces', 'autorisation', 'habilite', 'role',
    ),
    CATEGORY_FINANCIAL: (
        'jeton', 'jetons de presence', 'paiement', 'paiements', 'contestation', 'honoraire',
        'facture', 'remboursement', 'montant', 'indemnite',
    ),
}


def classify_request(subject='', body=''):
    """Retourne (catégorie, sensible). La première catégorie la plus spécifique gagne."""
    text = _norm(f'{subject}\n{body}')
    # Ordre de priorité : les catégories sensibles et spécifiques d'abord.
    priority = [
        CATEGORY_FINANCIAL, CATEGORY_PASSWORD, CATEGORY_MEDIA, CATEGORY_CONFERENCE,
        CATEGORY_NOTIFICATIONS, CATEGORY_DOCUMENTS, CATEGORY_SC, CATEGORY_PERMISSIONS,
        CATEGORY_SERVER, CATEGORY_ACCOUNT, CATEGORY_LOGIN, CATEGORY_NAVIGATION,
    ]
    for category in priority:
        if any(keyword in text for keyword in _KEYWORDS[category]):
            return category, category in SENSITIVE_CATEGORIES
    return CATEGORY_OTHER, False


def category_label(category):
    return CATEGORY_LABELS.get(category, CATEGORY_LABELS[CATEGORY_OTHER])


# ─── Base de connaissances statique (procédures officielles) ────────────────
# Ces procédures sont volontairement factuelles et stables ; les informations
# évolutives (communiqués, réunions, affectations) passent par les outils.
KNOWLEDGE = {
    'connexion': (
        "Pour vous connecter : ouvrez la plateforme, saisissez l'adresse e-mail associée à "
        "votre compte et votre mot de passe. Si l'accès est refusé, vérifiez que le compte "
        "est actif et que l'adresse est exacte. Les demandes sensibles nécessitent une "
        "authentification sur la plateforme sécurisée."
    ),
    'mot_de_passe': (
        "En cas de mot de passe oublié, utilisez la page de réinitialisation et le code à six "
        "chiffres envoyé à votre adresse e-mail. Le code est valable quinze minutes et limité "
        "à trois tentatives. Aucun mot de passe n'est transmis par e-mail."
    ),
    'compte': (
        "Un compte non reconnu peut provenir d'une adresse différente de celle enregistrée ou "
        "d'un compte non encore activé. L'assistance peut vérifier le statut de votre compte "
        "sur demande, sans divulguer de données confidentielles."
    ),
    'sous_commission': (
        "Votre sous-commission et votre groupe de travail figurent dans votre dossier expert "
        "sur la plateforme. Les affectations validées y sont affichées ; une proposition n'est "
        "pas une nomination."
    ),
    'navigation': (
        "Les espaces Experts, Coordination du Secrétariat technique et Comité de pilotage sont "
        "distincts. Le menu de gauche donne accès aux rubriques autorisées pour votre rôle. "
        "Si une rubrique est absente, elle n'est probablement pas ouverte à votre profil."
    ),
    'camera_micro': (
        "Si la caméra ou le microphone ne fonctionne pas : autorisez l'accès dans le navigateur, "
        "vérifiez qu'aucune autre application ne les utilise, rechargez la page, puis rejoignez "
        "à nouveau la salle. Testez votre matériel avant la réunion."
    ),
    'conference': (
        "Pour rejoindre une conférence, ouvrez la réunion concernée dans votre espace et "
        "utilisez le lien ou la salle indiquée. Le lien n'est valable que dans la fenêtre "
        "autorisée autour de l'heure prévue."
    ),
    'documents': (
        "Les documents accessibles dépendent de votre rôle et de la confidentialité du dossier. "
        "Un document indisponible peut être réservé à un autre profil ou en cours de publication."
    ),
    'notifications': (
        "Les notifications apparaissent dans votre espace et, selon vos préférences, par e-mail "
        "ou notification mobile. Vérifiez vos préférences de notification et vos courriers "
        "indésirables."
    ),
    'serveur': (
        "Une erreur serveur est généralement temporaire. Réessayez après quelques instants. "
        "Si le problème persiste, transmettez l'heure et le message d'erreur au support."
    ),
    'permissions': (
        "Les permissions dépendent de votre rôle et de vos mandats validés. Une adhésion "
        "proposée ne confère aucun droit tant qu'elle n'est pas confirmée par l'autorité "
        "compétente."
    ),
    'jetons_financier': (
        "Les contestations relatives aux jetons de présence et aux paiements relèvent d'un "
        "traitement administratif et financier. Elles sont transmises au responsable habilité "
        "pour examen ; aucune décision financière n'est prise automatiquement."
    ),
    'autre': (
        "Précisez votre demande (écran concerné, message d'erreur, heure) afin que le support "
        "puisse vous aider efficacement."
    ),
}


def knowledge_for(category):
    return KNOWLEDGE.get(category, KNOWLEDGE['autre'])
