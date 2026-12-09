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
    {
        'code': 'parcours-circuit-complet',
        'title': 'Défi du circuit normatif complet',
        'description': (
            "Un jeu pédagogique en quatorze étapes, de l'inscription fictive "
            "jusqu'à la publication simulée. Il ne crée, ne modifie et ne valide "
            "aucun dossier institutionnel."
        ),
        'difficulty': 'AVANCE',
        'max_team_size': 6,
        'order': 5,
        'steps': [
            {
                'title': "Inscription de l'expert",
                'instruction': "Quel principe faut-il appliquer à l'identité et à la structure d'origine ?",
                'choices': [
                    {'key': 'A', 'label': "Le nom de la structure suffit à activer l'expert."},
                    {'key': 'B', 'label': "Les pièces et la décision d'habilitation sont vérifiées séparément."},
                    {'key': 'C', 'label': "Un expert peut s'affecter lui-même immédiatement."},
                ],
                'correct_answer': 'B',
                'explanation': "L'inscription, la preuve d'origine et l'habilitation sont des contrôles distincts.",
                'points': 1,
            },
            {
                'title': "Choix de la structure d'origine",
                'instruction': "Comment traiter le rattachement à l'ACGT ?",
                'choices': [
                    {'key': 'A', 'label': "Comme une information de rattachement, sans droit automatique."},
                    {'key': 'B', 'label': "Comme une nomination automatique à tout poste technique."},
                    {'key': 'C', 'label': "Comme une autorisation financière."},
                ],
                'correct_answer': 'A',
                'explanation': "Le rattachement ACGT est une origine ; les capacités exigent un mandat explicite.",
                'points': 1,
            },
            {
                'title': "Affectation SC et groupe",
                'instruction': "Quel critère protège la cohérence de l'affectation ?",
                'choices': [
                    {'key': 'A', 'label': "Le groupe peut être choisi dans n'importe quelle SC."},
                    {'key': 'B', 'label': "Le groupe doit appartenir à la SC sélectionnée."},
                    {'key': 'C', 'label': "L'affectation est remplacée sans historique."},
                ],
                'correct_answer': 'B',
                'explanation': "Une affectation valide conserve l'historique et respecte la relation SC–groupe.",
                'points': 1,
            },
            {
                'title': "Cadrage du besoin",
                'instruction': "Que faut-il vérifier avant de rédiger une norme fictive ?",
                'choices': [
                    {'key': 'A', 'label': "Uniquement le titre provisoire."},
                    {'key': 'B', 'label': "Le besoin, le périmètre, les bénéficiaires et les contraintes."},
                    {'key': 'C', 'label': "La date de paiement prévue."},
                ],
                'correct_answer': 'B',
                'explanation': "Le cadrage documente le problème avant le choix de la solution.",
                'points': 1,
            },
            {
                'title': "Préparation du projet",
                'instruction': "Quelle pratique favorise une rédaction contrôlable ?",
                'choices': [
                    {'key': 'A', 'label': "Écraser les versions précédentes."},
                    {'key': 'B', 'label': "Conserver les versions, sources et contributions."},
                    {'key': 'C', 'label': "Diffuser le brouillon publiquement sans contrôle."},
                ],
                'correct_answer': 'B',
                'explanation': "La traçabilité des versions permet la revue et la reprise sans perte.",
                'points': 1,
            },
            {
                'title': "Travail en groupe",
                'instruction': "Comment une contribution doit-elle être traitée ?",
                'choices': [
                    {'key': 'A', 'label': "Anonymement et sans lien avec une clause."},
                    {'key': 'B', 'label': "Avec auteur, objet, version et décision de revue."},
                    {'key': 'C', 'label': "En remplaçant automatiquement le texte."},
                ],
                'correct_answer': 'B',
                'explanation': "Chaque contribution est contextualisée et soumise au circuit d'examen.",
                'points': 1,
            },
            {
                'title': "Préparation de réunion",
                'instruction': "Quelle condition précède la réunion simulée ?",
                'choices': [
                    {'key': 'A', 'label': "Un ordre du jour et les documents de travail sont identifiés."},
                    {'key': 'B', 'label': "Le paiement est fait avant examen."},
                    {'key': 'C', 'label': "Le vote est présumé acquis."},
                ],
                'correct_answer': 'A',
                'explanation': "La réunion est préparée avec un ordre du jour, des participants et des pièces.",
                'points': 1,
            },
            {
                'title': "Quorum et présence",
                'instruction': "Que faut-il contrôler au vote ?",
                'choices': [
                    {'key': 'A', 'label': "Le quorum applicable et les participants habilités."},
                    {'key': 'B', 'label': "Le nom de la structure uniquement."},
                    {'key': 'C', 'label': "Le nombre de commentaires reçus."},
                ],
                'correct_answer': 'A',
                'explanation': "La régularité du vote dépend du quorum et de la qualité des votants.",
                'points': 1,
            },
            {
                'title': "Vote pédagogique",
                'instruction': "Quelle trace produit un vote simulé ?",
                'choices': [
                    {'key': 'A', 'label': "Une décision officielle immédiate."},
                    {'key': 'B', 'label': "Une action confinée à la session, avec choix et résultat pédagogique."},
                    {'key': 'C', 'label': "Une modification de la norme réelle."},
                ],
                'correct_answer': 'B',
                'explanation': "Le vote du jeu est une donnée de simulation et ne touche aucun vote officiel.",
                'points': 1,
            },
            {
                'title': "Saisine de la CTC",
                'instruction': "Quel dossier peut être transmis à la CTC ?",
                'choices': [
                    {'key': 'A', 'label': "Un dossier incomplet sans référence."},
                    {'key': 'B', 'label': "Un dossier versionné, complet et accompagné des pièces requises."},
                    {'key': 'C', 'label': "N'importe quel brouillon personnel."},
                ],
                'correct_answer': 'B',
                'explanation': "La recevabilité exige un dossier identifié, versionné et documenté.",
                'points': 1,
            },
            {
                'title': "Examens CTC",
                'instruction': "Comment traiter les examens complémentaires ?",
                'choices': [
                    {'key': 'A', 'label': "Chaque examen est attribué selon le rôle habilité et son résultat est conservé."},
                    {'key': 'B', 'label': "Un seul rôle remplace tous les examens."},
                    {'key': 'C', 'label': "Les réserves sont supprimées après réception."},
                ],
                'correct_answer': 'A',
                'explanation': "Les rôles spécialisés examinent dans leur mandat et la trace reste visible.",
                'points': 1,
            },
            {
                'title': "Blocage et correction",
                'instruction': "Quelle réponse convient à un dossier incomplet ?",
                'choices': [
                    {'key': 'A', 'label': "Enregistrer la cause, le responsable, l'action corrective et la reprise."},
                    {'key': 'B', 'label': "Supprimer le dossier."},
                    {'key': 'C', 'label': "Ignorer la pièce manquante."},
                ],
                'correct_answer': 'A',
                'explanation': "Un blocage est explicite et permet une reprise contrôlée.",
                'points': 1,
            },
            {
                'title': "Arbitrage du pilotage",
                'instruction': "Quel principe encadre la décision finale ?",
                'choices': [
                    {'key': 'A', 'label': "Elle se déduit du score du jeu."},
                    {'key': 'B', 'label': "Elle suit l'autorité, le quorum et les pièces du circuit officiel."},
                    {'key': 'C', 'label': "Tout membre peut la publier."},
                ],
                'correct_answer': 'B',
                'explanation': "Le jeu n'accorde aucune autorité institutionnelle ; seule une décision habilitée compte.",
                'points': 1,
            },
            {
                'title': "Paiement fictif et clôture",
                'instruction': "Quel énoncé décrit correctement la fin de cette simulation ?",
                'choices': [
                    {'key': 'A', 'label': "Elle clôture la session d'entraînement sans créer de paiement ni publication."},
                    {'key': 'B', 'label': "Elle génère un reçu officiel."},
                    {'key': 'C', 'label': "Elle modifie les indemnités des participants."},
                ],
                'correct_answer': 'A',
                'explanation': "La clôture ne déclenche aucune opération financière ou institutionnelle.",
                'points': 1,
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
