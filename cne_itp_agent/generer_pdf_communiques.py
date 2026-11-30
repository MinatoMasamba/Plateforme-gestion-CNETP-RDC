# -*- coding: utf-8 -*-
"""PDF institutionnels CNE-ITP (gabarit embelli) : communiqué, courrier présidents, guide."""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from src import embelli as E  # noqa: E402
from reportlab.platypus import Paragraph, Spacer  # noqa: E402

DEST = os.path.join(BASE, "sorties", "pdf", "communiques")
os.makedirs(DEST, exist_ok=True)

LIEN_ANDROID = "https://workalldomain.pythonanywhere.com/app-store/telecharger/6/"
LIEN_WINDOWS = "https://workalldomain.pythonanywhere.com/app-store/telecharger/5/"
DATE = "23 novembre 2026"


def PB(t):
    return E.PH(t, E.body) if "<" in t else E.B(t)


def meta(titre1, titre2, sous, mention, stats):
    return {
        "titre1": titre1, "titre2": titre2, "sous_titre": sous, "mention": mention,
        "lignes": [("ÉMETTEUR", "EcoSysRDC — support technique CNE-ITP"),
                   ("DESTINATAIRES", "Experts des sous-commissions" if "experts" in sous.lower()
                    else "Présidents des sept sous-commissions"),
                   ("DATE", mention),
                   ("RÉFÉRENCE", "Communiqué institutionnel")],
        "stats": stats,
        "signature": "EcoSysRDC — Support technique",
        "bandeau_titre": titre1, "bandeau_sous": "EcoSysRDC · CNE-ITP",
    }


def construire(chemin, meta_d, elements):
    doc, canv = E.creer_doc(chemin, meta_d)
    doc.build(E.demarrer(elements), canvasmaker=canv)
    print("PDF:", chemin)


# ---------------------------------------------------------------- 1. Communiqué général
def communique_general():
    m = meta("Communiqué important", "Versions corrigées de l'application",
             "Mise à disposition des applications et organisation des réunions — experts CNE-ITP",
             "Kinshasa, le " + DATE,
             [("2", "PLATEFORMES : ANDROID · WINDOWS"), ("7", "SOUS-COMMISSIONS"),
              ("23/11", "SEMAINE DE RÉUNIONS"), ("1", "PLATEFORME DE RÉFÉRENCE")])
    el = [Paragraph("Communiqué officiel", E.kick),
          Paragraph("Mise à disposition des versions corrigées", E.h0),
          Paragraph("Commission nationale d'élaboration des normes des Infrastructures et Travaux publics", E.lead),
          PB("Chers membres de la Commission nationale d'élaboration des normes des Infrastructures et "
              "Travaux publics,"),
          PB("Dans le cadre de l'amélioration continue de notre plateforme numérique, nous vous informons "
              "que les difficultés de compatibilité rencontrées avec certaines versions précédemment "
              "distribuées de l'application Android ont fait l'objet de corrections."),
          PB("L'équipe technique d'<b>ECOSYS RDC</b> vous présente ses excuses pour les désagréments "
              "occasionnés et vous remercie pour votre compréhension."),
          Paragraph("1. Téléchargement des applications", E.h1),
          PB("Utilisez le lien correspondant à votre appareil. Le lien ouvre la page de connexion de la "
              "plateforme : connectez-vous avec vos identifiants habituels, puis lancez le téléchargement."),
          E.table([["Appareil", "Lien de téléchargement"],
                   ["Android (téléphone / tablette)", LIEN_ANDROID],
                   ["Windows (ordinateur PC)", LIEN_WINDOWS]],
                  [150, E.FW - 150]),
          Spacer(1, 6),
          E.box("iPhone / iPad",
                "En attendant la disponibilité d'une version adaptée à iOS, utilisez la plateforme Web "
                "depuis votre navigateur."),
          Paragraph("2. Organisation des réunions", E.h1),
          PB("Nous rappelons à l'ensemble des experts que <b>la plateforme CNE-ITP constitue le cadre de "
              "référence pour la programmation et le suivi des réunions de travail</b>."),
          PB("Les réunions des sous-commissions doivent désormais y être enregistrées afin de garantir une "
              "organisation harmonisée, une meilleure traçabilité des activités et un suivi transparent "
              "des participations."),
          Paragraph("3. Présences et jetons", E.h1),
          PB("L'enregistrement des réunions et des participations constitue un élément essentiel du "
              "dispositif de suivi des activités des experts."),
          PB("Les informations recueillies contribueront à l'établissement des états de présence et au "
              "traitement des jetons, conformément aux critères et dispositions définis par les autorités "
              "compétentes. Nous encourageons donc chaque expert à participer activement aux travaux et à "
              "veiller à la bonne traçabilité de ses interventions."),
          Paragraph("4. Formation et accompagnement", E.h1),
          PB("Des séances de formation seront prochainement organisées pour accompagner les utilisateurs "
              "dans la maîtrise de la plateforme. En attendant, notre équipe technique reste disponible "
              "pour toute difficulté relative à l'installation, à la connexion ou à l'utilisation de "
              "l'application."),
          PB("En cas de difficulté, signalez-la par mail en joignant, si possible, une capture d'écran "
              "illustrant le problème rencontré."),
          E.callout("La transformation numérique de la CNE-ITP repose sur notre capacité collective à "
                    "travailler de manière organisée, responsable et transparente."),
          Spacer(1, 8),
          PB("Nous vous remercions pour votre collaboration et votre engagement au service des travaux de "
              "normalisation en République démocratique du Congo."),
          Spacer(1, 14),
          E.PH("<b>Support technique ECOSYS RDC</b><br/>Accompagnement numérique de la CNE-ITP", E.cell),
          Spacer(1, 10),
          E.box("Pièce jointe", "Guide PDF d'installation et de prise en main de la plateforme CNE-ITP.")]
    construire(os.path.join(DEST, "Communique_versions_corrigees_2026-11-23.pdf"), m, el)


# ---------------------------------------------------------------- 2. Courrier présidents
def courrier_presidents():
    m = meta("Courrier officiel", "Réunions des sous-commissions",
             "Semaine du 23 novembre 2026 — présidents des sept sous-commissions",
             "Kinshasa, le " + DATE,
             [("7", "SOUS-COMMISSIONS"), ("1", "RÉUNION MINIMUM"), ("23/11", "SEMAINE 2026"),
              ("5", "VÉRIFICATIONS")])
    el = [Paragraph("Courrier officiel", E.kick),
          Paragraph("Organisation des réunions de travail", E.h0),
          Paragraph("Mesdames et Messieurs les Présidents des Sous-Commissions,", E.lead),
          PB("Dans le cadre de la consolidation des activités de la Commission nationale d'élaboration des "
              "normes des Infrastructures et Travaux publics (CNE-ITP), nous tenons à rappeler "
              "l'importance de l'utilisation effective de la plateforme numérique comme instrument central "
              "de coordination, d'organisation et de suivi des travaux."),
          E.box("Disposition demandée",
                "Les sept sous-commissions sont appelées à organiser chacune au moins une réunion de travail "
                "au cours de la semaine du 23 novembre 2026, en veillant à leur programmation et à leur "
                "enregistrement sur la plateforme CNE-ITP."),
          PB("Cette démarche constitue une étape importante dans la modernisation de notre organisation. "
              "Elle permettra notamment d'améliorer la visibilité des activités, de suivre l'engagement des "
              "membres et de disposer d'informations fiables sur la progression des travaux normatifs."),
          Paragraph("I. Organisation des réunions et suivi des présences", E.h1),
          PB("Chaque président est invité à prendre les dispositions nécessaires pour assurer la "
              "programmation des réunions de sa sous-commission et informer les membres concernés."),
          PB("<b>L'enregistrement des réunions et des présences dans la plateforme constitue un élément "
              "essentiel pour le suivi et la justification des activités réalisées.</b> Les états de "
              "participation ainsi constitués contribueront au traitement des jetons de présence, suivant "
              "les modalités arrêtées par les autorités compétentes."),
          PB("Au-delà de cet aspect, nous souhaitons instaurer une véritable culture de traçabilité, dans "
              "laquelle chaque contribution, réunion et activité peut être correctement documentée."),
          Paragraph("II. Mise à disposition des applications", E.h1),
          PB("Des versions corrigées des applications sont mises à votre disposition. Les liens ouvrent la "
              "page de connexion de la plateforme : connectez-vous avec vos identifiants, puis lancez le "
              "téléchargement."),
          E.table([["Plateforme", "Lien"],
                   ["Android (téléphones et tablettes)", LIEN_ANDROID],
                   ["Windows (ordinateurs PC)", LIEN_WINDOWS]],
                  [150, E.FW - 150]),
          Spacer(1, 6),
          PB("Les utilisateurs disposant d'un iPhone pourront, dans l'intervalle, accéder à la version Web "
              "de la plateforme. Nous recommandons à chaque responsable de vérifier l'installation de "
              "l'application et l'accès à son espace personnel avant la programmation de sa réunion."),
          Paragraph("III. Accompagnement technique et formation", E.h1),
          PB("L'équipe technique d'<b>ECOSYS RDC</b> reste mobilisée pour vous assister dans l'installation "
              "des applications, la création des réunions et l'utilisation des principales fonctionnalités "
              "de votre espace de travail. Des supports explicatifs, notamment des guides PDF et des "
              "démonstrations vidéo, pourront être utilisés pour faciliter la prise en main."),
          E.callout("Aucune difficulté technique ne devrait rester sans signalement : nous invitons les "
                    "responsables concernés à contacter rapidement le support afin de recevoir "
                    "l'assistance appropriée."),
          Paragraph("IV. Documentation et vérifications techniques", E.h1),
          PB("Un document PDF explicatif accompagne cette communication. Il présente les informations "
              "essentielles relatives à l'installation, à l'accès à la plateforme et à l'organisation des "
              "réunions. Après installation, chaque utilisateur est invité à :"),
          E.table([["#", "Vérification à effectuer"],
                   ["1", "Confirmer que l'application s'ouvre correctement sur l'appareil."],
                   ["2", "Vérifier l'accès à l'espace personnel."],
                   ["3", "Consulter les fonctionnalités disponibles pour sa fonction."],
                   ["4", "Vérifier l'accès à l'espace de programmation et de suivi des réunions."],
                   ["5", "Signaler toute erreur, en précisant le type d'appareil utilisé."]],
                  [28, E.FW - 28]),
          Paragraph("V. Engagement et responsabilité des sous-commissions", E.h1),
          PB("La plateforme CNE-ITP est appelée à devenir un véritable instrument de référence pour le "
              "suivi des activités normatives. Son efficacité dépend de l'implication de tous les acteurs, "
              "et particulièrement des responsables chargés de coordonner les travaux au sein des "
              "sous-commissions."),
          PB("Nous comptons donc sur votre leadership pour encourager une utilisation régulière, rigoureuse "
              "et responsable de cet outil."),
          E.callout("Notre ambition commune est de faire de la CNE-ITP une Commission dont les travaux sont "
                    "non seulement réalisés avec expertise, mais également organisés, documentés et suivis "
                    "avec transparence."),
          Spacer(1, 8),
          PB("Nous vous remercions pour votre collaboration, votre disponibilité et votre engagement au "
              "service de cette dynamique institutionnelle. Veuillez agréer, Mesdames et Messieurs les "
              "Présidents, l'expression de notre considération distinguée."),
          Spacer(1, 14),
          E.PH("<b>Support technique ECOSYS RDC</b><br/>Accompagnement technique et numérique de la CNE-ITP",
              E.cell),
          Spacer(1, 10),
          E.box("Pièce jointe", "Guide PDF d'installation et de prise en main de la plateforme CNE-ITP.")]
    construire(os.path.join(DEST, "Courrier_presidents_sous_commissions_2026-11-23.pdf"), m, el)


# ---------------------------------------------------------------- 3. Guide d'installation
def guide_installation():
    m = meta("Guide pratique", "Installation et prise en main",
             "Application CNE-ITP — Android, Windows et version Web",
             "Édition du " + DATE,
             [("2", "PLATEFORMES"), ("5", "VÉRIFICATIONS"), ("3", "ÉTAPES CLÉS"), ("1", "SUPPORT")])
    el = [Paragraph("Guide pratique", E.kick),
          Paragraph("Installation et prise en main", E.h0),
          Paragraph("Application CNE-ITP — Android, Windows et version Web", E.lead),
          PB("Ce guide décrit l'installation des applications corrigées, la connexion à votre espace "
              "personnel et les vérifications à effectuer avant de programmer une réunion."),
          Paragraph("1. Avant de commencer", E.h1),
          E.table([["Élément", "Exigence"],
                   ["Identifiants", "Compte actif sur la plateforme CNE-ITP (adresse e-mail enregistrée)."],
                   ["Android", "Android 8 ou version ultérieure ; autorisation d'installer une application hors magasin."],
                   ["Windows", "Windows 10 ou 11 ; droits d'installation sur le poste."],
                   ["Connexion", "Accès Internet stable."],
                   ["iPhone", "Utiliser la version Web depuis Safari ou Chrome."]],
                  [90, E.FW - 90]),
          Paragraph("2. Liens de téléchargement", E.h1),
          PB("Les liens ouvrent la page de connexion de la plateforme. Connectez-vous avec vos identifiants "
              "habituels : vous serez ensuite dirigé vers l'espace de téléchargement."),
          E.table([["Plateforme", "Lien"],
                   ["Android (APK)", LIEN_ANDROID],
                   ["Windows (PC)", LIEN_WINDOWS]],
                  [110, E.FW - 110]),
          Paragraph("3. Installation sur Android", E.h1),
          PB("<b>1.</b> Ouvrez le lien Android, connectez-vous, puis lancez le téléchargement du fichier APK."),
          PB("<b>2.</b> À l'ouverture du fichier, autorisez l'installation depuis cette source si Android "
              "le demande (Paramètres → Sécurité → Installer des applications inconnues)."),
          PB("<b>3.</b> Installez l'application, ouvrez-la et connectez-vous avec votre compte CNE-ITP."),
          Paragraph("4. Installation sur Windows", E.h1),
          PB("<b>1.</b> Ouvrez le lien Windows, connectez-vous, puis téléchargez le fichier d'installation."),
          PB("<b>2.</b> Exécutez le fichier. Si Windows affiche un avertissement, choisissez "
              "« Informations complémentaires » puis « Exécuter quand même »."),
          PB("<b>3.</b> Terminez l'installation, ouvrez l'application et connectez-vous."),
          Paragraph("5. Vérifications après installation", E.h1),
          E.table([["#", "À vérifier"],
                   ["1", "L'application s'ouvre correctement sur l'appareil."],
                   ["2", "L'accès à l'espace personnel fonctionne."],
                   ["3", "Les fonctionnalités de votre fonction sont visibles."],
                   ["4", "L'espace de programmation et de suivi des réunions est accessible."],
                   ["5", "Toute erreur est signalée, avec le type d'appareil et une capture d'écran."]],
                  [28, E.FW - 28]),
          Paragraph("6. Programmer et enregistrer une réunion", E.h1),
          PB("La plateforme est le cadre de référence : créez la réunion dans votre espace (date, ordre du "
              "jour, participants), puis enregistrez sa tenue et les présences à l'issue de la séance. Ces "
              "enregistrements alimentent les états de présence et le suivi des jetons."),
          Paragraph("7. Support", E.h1),
          E.callout("En cas de difficulté : écrivez au support technique en décrivant le problème et en "
                    "joignant une capture d'écran. Précisez la plateforme utilisée (Android, Windows ou Web) "
                    "et, le cas échéant, le message d'erreur affiché."),
          Spacer(1, 12),
          E.PH("<b>Support technique ECOSYS RDC</b><br/>Accompagnement numérique de la CNE-ITP", E.cell)]
    construire(os.path.join(DEST, "Guide_installation_prise_en_main_CNE-ITP.pdf"), m, el)


if __name__ == "__main__":
    communique_general()
    courrier_presidents()
    guide_installation()
