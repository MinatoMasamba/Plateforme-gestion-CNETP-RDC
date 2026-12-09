"""Crée les scénarios d'entraînement de base (idempotent)."""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.simulation.models import SimulationScenario

SCENARIOS = [
    {
        'code': 'coquille-projet-norme',
        'title': 'Détecter une coquille dans un projet de norme',
        'description': (
            "Un projet de norme contient une incohérence rédactionnelle. "
            "L'équipe doit la repérer, la qualifier et proposer une correction "
            "avant la transmission."
        ),
        'difficulty': 'INITIATION',
        'max_team_size': 3,
        'order': 1,
        'steps': [
            {
                'title': 'Lire le projet',
                'instruction': "Identifiez le passage qui ne respecte pas la terminologie retenue.",
            },
            {
                'title': 'Qualifier l\'écart',
                'instruction': "Décrivez la nature de l'écart (coquille, ambiguïté, incohérence).",
            },
            {
                'title': 'Proposer une correction',
                'instruction': "Formulez une correction rédactionnelle traçable.",
            },
        ],
    },
    {
        'code': 'seuil-decisionnel',
        'title': 'Franchir un seuil décisionnel en sous-commission',
        'description': (
            "La sous-commission doit statuer sur un point de décision. "
            "L'équipe prépare l'argumentaire, vérifie le quorum et formalise la décision."
        ),
        'difficulty': 'INTERMEDIAIRE',
        'max_team_size': 4,
        'order': 2,
        'steps': [
            {
                'title': 'Cadrer la décision',
                'instruction': "Rappelez l'objet de la décision et les textes applicables.",
            },
            {
                'title': 'Vérifier les conditions',
                'instruction': "Contrôlez le quorum et la régularité de la saisine.",
            },
            {
                'title': 'Formaliser la décision',
                'instruction': "Rédigez la décision et son relevé de conclusions.",
            },
        ],
    },
    {
        'code': 'norme-ou-guide',
        'title': 'Choisir entre norme et guide',
        'description': (
            "L'équipe doit déterminer si le sujet doit faire l'objet d'une norme "
            "ou d'un guide, en explicitant les critères du choix."
        ),
        'difficulty': 'INTERMEDIAIRE',
        'max_team_size': 4,
        'order': 3,
        'steps': [
            {
                'title': 'Analyser le besoin',
                'instruction': "Décrivez le besoin et les destinataires visés.",
            },
            {
                'title': 'Comparer les options',
                'instruction': "Listez les arguments pour la norme et pour le guide.",
            },
            {
                'title': 'Recommander',
                'instruction': "Proposez une recommandation motivée et sa feuille de route.",
            },
        ],
    },
    {
        'code': 'parametre-national',
        'title': 'Paramètre national et exigence internationale',
        'description': (
            "Un paramètre national doit être défini sans affaiblir une exigence "
            "internationale. L'équipe arbitre et documente sa position."
        ),
        'difficulty': 'AVANCE',
        'max_team_size': 4,
        'order': 4,
        'steps': [
            {
                'title': 'Identifier les contraintes',
                'instruction': "Repérez les exigences internationales et les réalités nationales.",
            },
            {
                'title': 'Arbitrer',
                'instruction': "Proposez un paramètre national justifié et non dérogatoire.",
            },
            {
                'title': 'Documenter',
                'instruction': "Rédigez la note de position à joindre au dossier.",
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Crée les scénarios d'entraînement de base s'ils n'existent pas."

    @transaction.atomic
    def handle(self, *args, **options):
        created = 0
        for payload in SCENARIOS:
            _, was_created = SimulationScenario.objects.update_or_create(
                code=payload['code'],
                defaults={
                    'title': payload['title'],
                    'description': payload['description'],
                    'difficulty': payload['difficulty'],
                    'max_team_size': payload['max_team_size'],
                    'order': payload['order'],
                    'steps': payload['steps'],
                    'is_active': True,
                },
            )
            created += int(was_created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Scénarios prêts : {len(SCENARIOS)} (nouveaux : {created})."
            )
        )
