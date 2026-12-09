# -*- coding: utf-8 -*-
"""Rapport & proposition au Cabinet : participation à distance par vidéoconférence."""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from src import embelli as E  # noqa: E402
from reportlab.platypus import Paragraph, Spacer  # noqa: E402

DEST = os.path.join(BASE, "sorties", "pdf", "communiques")
os.makedirs(DEST, exist_ok=True)
SORTIE = os.path.join(DEST, "Rapport_Proposition_Videoconference_Cabinet_2026-11-26.pdf")


def PB(t):
    return E.PH(t, E.body) if "<" in t else E.B(t)


META = {
    "titre1": "Rapport & Proposition",
    "titre2": "Vidéoconférence",
    "sous_titre": "Participation à distance — Atelier du 30 novembre 2026",
    "mention": "Kinshasa, le 26 novembre 2026",
    "lignes": [("ÉMETTEUR", "EcoSysRDC — Support technique CNE-ITP"),
               ("DESTINATAIRE", "Cabinet — Secrétariat Technique CNE-ITP"),
               ("DATE", "26 novembre 2026"),
               ("RÉFÉRENCE", "Communiqué n°010/CNE-ITP/CT/2026")],
    "stats": [("30/11", "DATE DE L'ATELIER"), ("7", "SOUS-COMMISSIONS"),
              ("153", "EXPERTS INFORMÉS"), ("1", "DISPOSITIF DE VALIDATION")],
    "signature": "EcoSysRDC — Support technique",
    "bandeau_titre": "Rapport et proposition — Vidéoconférence",
    "bandeau_sous": "EcoSysRDC · CNE-ITP",
}


def construire():
    el = [
        Paragraph("Note au Cabinet", E.kick),
        Paragraph("Participation à distance par vidéoconférence", E.h0),
        Paragraph("Atelier de formation des Sous-Commissions et Groupes de Travail — "
                  "lundi 30 novembre 2026, Institut National des Arts (INA), Kasa-Vubu", E.lead),
        PB("La présente note expose le dispositif envisagé pour permettre à certains experts de "
           "participer à l'atelier de formation du 30 novembre 2026 par vidéoconférence, et "
           "sollicite l'approbation du Cabinet sur les modalités de justification et de "
           "comptabilisation des présences."),

        Paragraph("1. Contexte", E.h1),
        PB("Le Communiqué n°010/CNE-ITP/CT/2026, signé le 25 novembre 2026 par le Directeur de "
           "Cabinet, annonce la tenue de l'<b>atelier de formation des Sous-Commissions et "
           "Groupes de Travail</b> le <b>lundi 30 novembre 2026, de 08h00 à 16h30</b>, dans la "
           "grande salle de l'Institut National des Arts (INA), commune de Kasa-Vubu, à Kinshasa."),
        PB("Cet atelier vise l'appropriation commune de la doctrine normative, de l'architecture "
           "documentaire et l'accélération des travaux de normalisation. Les Présidents, "
           "Vice-Présidents, Rapporteurs et Secrétaires des Sous-Commissions y sont attendus en "
           "priorité."),
        PB("Or, plusieurs experts résident ou séjournent à l'étranger et ne peuvent se déplacer "
           "dans les délais. D'autres, présents au pays, peuvent être empêchés pour des raisons "
           "justifiées. Il convient d'encadrer ces situations de manière uniforme et transparente."),

        Paragraph("2. Objet de la proposition", E.h1),
        E.box("Objet",
              "Autoriser, à titre exceptionnel, la participation à distance par vidéoconférence à "
              "l'atelier du 30 novembre 2026, réserver cette faculté aux personnes se trouvant à "
              "l'étranger, et soumettre toute absence à une justification écrite validée par le "
              "Secrétariat Technique."),
        PB("La proposition ne modifie ni le programme ni le lieu de l'atelier. Elle ajoute un canal "
           "de participation encadré, afin que la présence effective des experts concernés puisse "
           "être constatée et comptabilisée."),

        Paragraph("3. Public concerné et conditions d'éligibilité", E.h1),
        E.table([["Situation", "Condition", "Suite"],
                 ["Expert à l'étranger", "Justification écrite de la présence hors du pays, "
                  "transmise au Secrétariat Technique", "Participation en vidéoconférence ; "
                  "présence comptabilisée"],
                 ["Expert au pays empêché", "Justification écrite apportée au Secrétariat "
                  "Technique pour validation", "Absence justifiée, sous réserve de validation"],
                 ["Sans justification validée", "Aucune", "Considéré comme absent"]],
                [120, 210, E.FW - 330]),
        Spacer(1, 6),
        PB("La vidéoconférence est une <b>exception strictement réservée aux personnes qui se "
           "trouvent à l'étranger</b>. Elle ne saurait être invoquée par des personnes présentes "
           "au pays, dont la situation relève de la justification d'absence."),

        Paragraph("4. Modalités de participation à distance", E.h1),
        PB("Les participants retenus pourront suivre l'intégralité des travaux en direct, "
           "interagir avec les autres participants et poser leurs questions par écrit ou à l'oral, "
           "selon les séquences du programme (exposés thématiques, séance de questions-réponses, "
           "atelier de simulation)."),
        PB("Leur présence sera <b>comptabilisée</b> au même titre que celle des participants "
           "présents dans la salle, sur la base de la feuille de présence et du journal de "
           "connexion de la session."),

        Paragraph("5. Dispositif technique requis", E.h1),
        E.table([["Élément", "Exigence"],
                 ["Plateforme", "Service de visioconférence sécurisé, lien unique par session, "
                  "salle d'attente et modération"],
                 ["Connexion", "Connexion Internet stable ; test préalable obligatoire"],
                 ["Équipement", "Ordinateur ou smartphone avec caméra et microphone"],
                 ["Traçabilité", "Journal des connexions et horodatage pour la comptabilisation"],
                 ["Assistance", "Support technique EcoSysRDC avant et pendant l'atelier"]],
                [130, E.FW - 130]),
        Spacer(1, 6),
        PB("Un test technique sera organisé la veille (29 novembre 2026) avec les participants "
           "retenus, afin d'écarter les difficultés de connexion le jour de l'atelier."),

        Paragraph("6. Procédure de justification et de validation", E.h1),
        E.table([["#", "Étape", "Responsable"],
                 ["1", "Transmission écrite de la justification et des pièces au Secrétariat "
                  "Technique, au plus tard le 28 novembre 2026 à 17h00", "Expert concerné"],
                 ["2", "Accusé de réception et instruction du dossier", "Secrétariat Technique"],
                 ["3", "Validation ou rejet motivé ; publication de la liste des participants "
                  "autorisés", "Secrétariat Technique"],
                 ["4", "Communication du lien de connexion aux seuls participants validés",
                  "EcoSysRDC"]],
                [28, E.FW - 158, 130]),
        Spacer(1, 6),
        PB("Seules les justifications <b>écrites et validées</b> sont opposables. À défaut, "
           "l'intéressé est considéré comme absent."),

        Paragraph("7. Comptabilisation des présences", E.h1),
        PB("La présence est constatée à partir de deux sources : la feuille d'émargement physique "
           "pour la salle, et le journal de connexion horodaté pour la vidéoconférence. Les deux "
           "sources sont consolidées par le Secrétariat Technique, en cohérence avec le dispositif "
           "de suivi des activités et le traitement des jetons de présence."),

        Paragraph("8. Gouvernance et rôles", E.h1),
        E.table([["Acteur", "Rôle"],
                 ["Cabinet / Secrétariat Technique", "Approbation du dispositif, validation des "
                  "justifications, arbitrage et communication officielle"],
                 ["EcoSysRDC", "Mise en place technique, support, journal de connexion, "
                  "consolidation des présences"],
                 ["Présidents de Sous-Commissions", "Relais auprès des membres, transmission des "
                  "justifications dans les délais"]],
                [180, E.FW - 180]),

        Paragraph("9. Risques et mesures d'atténuation", E.h1),
        E.table([["Risque", "Mesure"],
                 ["Connectivité instable", "Test préalable, consignes techniques, repli audio"],
                 ["Usurpation ou prête-nom", "Lien nominatif, salle d'attente, identification à "
                  "l'entrée"],
                 ["Justifications tardives", "Échéance fixée au 28/11/2026 à 17h00"],
                 ["Surcharge de la session", "Modération, limitation aux seuls participants "
                  "validés"]],
                [180, E.FW - 180]),

        Paragraph("10. Calendrier indicatif", E.h1),
        E.table([["Date", "Étape"],
                 ["26/11/2026", "Diffusion de l'information aux experts et ouverture des "
                  "justifications"],
                 ["27–28/11/2026", "Réception, instruction et validation des justifications"],
                 ["29/11/2026", "Test technique de la salle virtuelle"],
                 ["30/11/2026", "Atelier de formation (08h00–16h30) et comptabilisation"]],
                [130, E.FW - 130]),

        Paragraph("11. Recommandation", E.h1),
        PB("Au vu de ce qui précède, il est recommandé au Cabinet de :"),
        PB("1. approuver le principe de la participation à distance par vidéoconférence, à titre "
           "exceptionnel et pour les seules personnes se trouvant à l'étranger ;"),
        PB("2. fixer l'échéance de justification au 28 novembre 2026 à 17h00 et désigner un point "
           "focal au Secrétariat Technique ;"),
        PB("3. autoriser la comptabilisation des présences sur la base des deux sources "
           "consolidées ;"),
        PB("4. valider la liste des participants autorisés avant la communication des liens."),
        E.callout("Le dispositif proposé garantit l'égalité de traitement, la traçabilité des "
                  "présences et la continuité des travaux de normalisation, sans modifier "
                  "l'organisation de l'atelier."),
        Spacer(1, 10),
        PB("Nous restons à la disposition du Cabinet pour toute précision complémentaire."),
        Spacer(1, 16),
        E.PH("<b>EcoSysRDC — Support technique</b><br/>Accompagnement numérique de la CNE-ITP",
              E.cell),
        Spacer(1, 6),
        E.PH("Secrétariat Technique — CNE-ITP", E.cell),
    ]
    doc, canv = E.creer_doc(SORTIE, META)
    doc.build(E.demarrer(el), canvasmaker=canv)
    print("PDF:", SORTIE)


if __name__ == "__main__":
    construire()
