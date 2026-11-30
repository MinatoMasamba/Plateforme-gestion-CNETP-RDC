# -*- coding: utf-8 -*-
"""Interface de commande de l'agent de diffusion CNE-ITP.

Sous-commandes :
  preparer           -> registre + statistiques + CSV de suivi
  simuler            -> PDF + brouillons .eml + recapitulatif de validation (pas d'envoi)
  envoyer            -> envoi reel — exige --autorisation=CNE-ITP-2026
"""
import json
import sys

from src import analyse, courriels, envoi, gabarits, pdf as pdfs
from src import config


def _requiert_env():
    if not config.EMAIL_CONFIG_OK:
        sys.exit("Configuration e-mail incomplète : renseignez HÔTE_EMAIL, EMAIL_HOST_USER et "
                 "MOT_DE_PASSE_HÔTE_EMAIL dans le fichier .env (sans les afficher).")
    if not config.SITE_URL:
        sys.exit("URL_DU_SITE manquante dans .env.")


def preparer():
    bundle = analyse.construire_registre()
    par_tome = analyse.repartition_par_tome(bundle)
    totaixo = analyse.totaux_consolides(bundle)
    brouillons_bund = courriels.construire_messages(bundle, par_tome, None)
    csv_chemin = courriels.csv_suivi(bundle, brouillons_bund, par_tome)
    print()
    print("=== PRÉPARATION CNE-ITP (copie base %s) ===" % config.TIMESTAMP_SOURCE)
    print("Experts analysés : %d" % totaixo["total_experts"])
    print("Adresses distinctes : %d" % totaixo["adresses_uniques"])
    print("CSV de suivi : %s" % csv_chemin)
    json.dump({"totaux": totaixo,
               "nominations_sans_compte": sum(1 for n in bundle["nominations"] if n["sans_compte"]),
               "ambigus": sum(1 for n in bundle["nominations"] if n["ambigu"]),
               "emails_partages": bundle["emails_partages"],
               "doublons_nom": bundle["doublons_nom"]},
              open(config.CSV_DIR / "audit_registre.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    return bundle, par_tome, totaixo, brouillons_bund


def simuler():
    bundle, par_tome, totaixo, brouillons_bund = preparer()

    nomine_sans = sum(1 for n in bundle["nominations"] if n["sans_compte"])
    nom_pdf_bilan = pdfs.bilan_general_pdf(totaixo, par_tome, nomines_sans_compte=nomine_sans)
    nom_pdf_ecarts = pdfs.rapports_ecarts_pdf(bundle, par_tome)

    # Exemples par cas
    vus = {}
    for m in brouillons_bund["relances"]:
        if m["cas"] not in vus:
            eu = next(e for e in bundle["experts"] if e["id"] == m["id"])
            vus[m["cas"]] = eu
    exemples_relance = [{"cas": cas, "expert": eu} for cas, eu in vus.items()]
    nom_pdf_apercu = pdfs.apercu_messages_pdf(exemples_relance) if exemples_relance else None

    presents = brouillons_bund["presidents"]
    anoms = brouillons_bund["anomalies"]
    exclus = brouillons_bund["exclusions"]

    print()
    print("=== SIMULATION (dry-run, aucun envoi) ===")
    nb_pdf = sum(1 for x in [nom_pdf_bilan, nom_pdf_ecarts, nom_pdf_apercu] if x) + len(presents)
    print("PDF générés : %d" % nb_pdf)
    if nom_pdf_bilan:
        print("  - %s" % nom_pdf_bilan)
    if nom_pdf_ecarts:
        print("  - %s" % nom_pdf_ecarts)
    if nom_pdf_apercu:
        print("  - %s" % nom_pdf_apercu)
    for p in presents:
        print("  - %s (président %s — %s — statut : %s)" %
              (p["pdf"], p["president"], p["email"], p["statut"]))
    print()
    print("Bilan hebdomadaire préparé  : %d messages" % len(brouillons_bund["bilan"]))
    par_cas = brouillons_bund.get("relances_par_cas", {})
    for cas in sorted(par_cas):
        print("Relances cas %s            : %d messages" % (cas, len(par_cas[cas])))
    print("Relances individuelles     : %d messages" % len(brouillons_bund["relances"]))
    print("Rapports présidents        : %d messages (PDF ci-dessus)" % len(presents))
    print("Exclusions des messages    : %d (motifs ci-dessous)" % len(exclus))
    vus_excl = set()
    for x in exclus:
        if x["email"] in vus_excl:
            continue
        vus_excl.add(x["email"])
        print("  ! %s — %s — %s" % (x["nom"], x["email"], x["motif"]))
    print("Relances bloquées (anomalies d'adresse) : %d" % len(anoms))
    for a in anoms:
        print("  ! %s — %s — %s (cas %s non diffusé en personnalisé)" %
              (a["nom"], a["email"], a["motif"], a["cas_initiale"]))
    print()
    print("Présidences sans adresse établie (anomalies à traiter) :")
    for t in sorted(par_tome):
        info = par_tome[t]
        if not info["president_nom"] or not info["president_email"]:
            print("  ! Tome %d (%s) — président : %s — email : %s"
                  % (t, info["code"], info["president_nom"] or "non établi",
                     info["president_email"] or "aucune (à obtenir via le secrétariat)"))
    print()
    print("Tous les brouillons .eml : %s" % config.BROUILLONS_DIR)
    print("Aucun e-mail n'a été envoyé. Utilisez `python main.py envoyer --autorisation=CNE-ITP-2026`")
    print("pour lancer l'envoi réel.")
    return brouillons_bund


def envoyer(autorisation: str):
    _requiert_env()
    if autorisation != config.ENVoyer_EXPRESSIF:
        sys.exit("Autorisation requise invalide. Mode simulation uniquement (dry-run).")
    bundle, par_tome, totaixo, brouillons_bund = preparer()
    messages = []
    for m in brouillons_bund["bilan"]:
        messages.append({"categorie": "bilan", "eml_path": m["eml"], "adresse": m["email"]})
    for m in brouillons_bund["relances"]:
        messages.append({"categorie": "relance", "eml_path": m["eml"], "adresse": m["email"],
                         "suffixe": m["cas"]})
    for p in brouillons_bund["presidents"]:
        messages.append({"categorie": "president", "eml_path": p["eml"], "adresse": p["email"],
                         "suffixe": "t%d" % p["tome"]})
    print("Envoi de %d messages (bilan %d, relances %d, présidentiels %d) au débit de ~1 / %d s"
          % (len(messages),
             sum(1 for x in messages if x["categorie"] == "bilan"),
             sum(1 for x in messages if x["categorie"] == "relance"),
             sum(1 for x in messages if x["categorie"] == "president"),
             int(config.VITESSE_ENVOI_S)))

    def reporter(categ, adresse, etat):
        print("  [%s] %s -> %s" % (categ, adresse[:6] + "***", etat))

    resultat = envoi.envoyer_tous(messages, reporter=reporter)
    print()
    print("Envoyés : %d | Ignorés (déjà envoyés) : %d | Échecs : %d"
          % (resultat["envoyes"], resultat["ignores"], len(resultat["echecs"])))
    for e in resultat["echecs"]:
        print(" ! échec " + e["adresse"] + " : " + e["erreur"])
    print("Historique d'envoi : " + str(config.HISTORIQUE))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    commande = sys.argv[1]
    if commande == "preparer":
        preparer()
    elif commande == "simuler":
        simuler()
    elif commande == "envoyer":
        auto = ""
        for i, arg in enumerate(sys.argv[2:]):
            if arg.startswith("--autorisation="):
                auto = arg.split("=", 1)[1]
        envoyer(auto)
    else:
        print("Commande inconnue : " + commande)


if __name__ == "__main__":
    main()
