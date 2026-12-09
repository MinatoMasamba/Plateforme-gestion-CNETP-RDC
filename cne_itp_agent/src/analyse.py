"""Constitution du registre unique et des statistiques CNE-ITP.

Conventions :
- Les chiffres proviennent d'une copie de la base arrete au 02/11/2026.
- La nomination officielle (annexe 2 du communique n°003) prime pour le rattachement.
"""
from collections import defaultdict

from . import data as d

SEUIL_INACTIVITE = "2026-10-16"  # derniere_connexion <= seuil => expert inactif (cas D)


def construire_registre():
    experts = d.charger_experts()
    nominations = d.charger_nominations()
    presidences = d.charger_presidences()
    anomalies = d.charger_anomalies()
    resume = d.charger_resume()

    nomins_par_id = defaultdict(list)
    nomins_ambigu_par_id = defaultdict(list)
    nomins_sans_compte_par_tome = defaultdict(list)
    for n in nominations:
        for i in n["ids_apparies"]:
            nomins_par_id[i].append(n)
            if n["ambigu"]:
                nomins_ambigu_par_id[i].append(n)
        if n["sans_compte"]:
            cle = n["tome"] if n["tome"] is not None else "ST"
            nomins_sans_compte_par_tome[cle].append(n)

    motif_anomalie = {}
    for a in anomalies:
        if a["origine"] != "Base":
            continue
        try:
            ident = str(int(a["identifiant"]))
        except ValueError:
            continue
        motif = a["motif"]
        ancien = motif_anomalie.get(ident)
        if not ancien or ("adresse" in motif and "adresse" not in ancien):
            motif_anomalie[ident] = motif

    emails_vus = defaultdict(list)
    for e in experts:
        emails_vus[e["email"]].append(e["id"])
    emails_partages = {mail: ids for mail, ids in emails_vus.items() if len(ids) > 1}

    noms_norm_vus = defaultdict(list)
    for e in experts:
        noms_norm_vus[d.normaliser_nom_pour_comparaison(e["nom_complet"])].append(e["id"])
    doublons_nom = {n: ids for n, ids in noms_norm_vus.items() if len(ids) > 1}

    for e in experts:
        nomins = nomins_par_id.get(e["id"], [])
        e["reg"] = {
            "expert": e,
            "nominations": [n for n in nomins if n["sous_commission_annexe"] != "SECRÉTARIAT TECHNIQUE"],
            "nomination_annexe1": [n for n in nomins if n["sous_commission_annexe"] == "SECRÉTARIAT TECHNIQUE"],
            "nominations_ambigues": bool(nomins_ambigu_par_id.get(e["id"])),
            "email_partage": e["email"] in emails_partages,
            "motif_anomalie": motif_anomalie.get(e["id"], ""),
            "tome": e["tome"],
            "rattachement_incertain": bool(
                "Correspondance à vérifier" in e["situation_rapprochement"]
                or nomins_ambigu_par_id.get(e["id"])
                or "Absent de l’annexe" in e["situation_rapprochement"]
            ),
            "noms_doublons": doublons_nom.get(d.normaliser_nom_pour_comparaison(e["nom_complet"]), []),
        }

    return {
        "experts": experts,
        "nominations": nominations,
        "presidences": presidences,
        "anomalies": anomalies,
        "resume": resume,
        "emails_partages": emails_partages,
        "doublons_nom": doublons_nom,
        "nomins_sans_compte_par_tome": nomins_sans_compte_par_tome,
    }


def totaux_consolides(bundle):
    exp = bundle["experts"]
    return {
        "total_experts": len(exp),
        "hors_admin": len(exp),
        "connectes": sum(1 for e in exp if e["connecte"]),
        "jamais_connectes": sum(1 for e in exp if e["jamais_connecte"]),
        "profils_complets": sum(1 for e in exp if e["profil_complet"]),
        "profils_incomplets": sum(1 for e in exp if e["profil_incomplet"]),
        "adresses_uniques": len({e["email"] for e in exp}),
        "nouveaux_depuis_22_10": sum(1 for e in exp if e["nouveau"]),
        "sessions_total": sum(e["sessions"] for e in exp),
        "minutes_suivies": sum(e["minutes"] for e in exp),
        "adresses_confirmees": sum(1 for e in exp if e["verification_email"].strip().lower() == "confirmee"),
    }


def cas_relance(e):
    """Cas A/B/C/D ; None = pas de relance personnalisee."""
    if e["jamais_connecte"]:
        return "A"
    if e["profil_incomplet"]:
        return "B"
    if e["reg"]["rattachement_incertain"]:
        return "C"
    if e["derniere_connexion"][:10] <= SEUIL_INACTIVITE:
        return "D"
    return None


def repartition_par_tome(bundle):
    par_tome = {}
    for t, (code, nom) in d.TOITRES.items():
        par_tome[t] = {
            "tome": t, "code": code, "nom": nom,
            "president_nom": "", "president_email": "", "president_statut": "",
            "president_note": "", "president_id": "",
            "nomines_absents_base": [],       # listes A
            "en_base_absents_communiques": [],  # liste B
            "presentes_deux_sources": [],
            "jamais_connectes": [],           # liste C
            "profil_incomplet": [],           # liste D
            "actifs": [],                     # liste E
            "rattachement_incertain": [],     # liste F
            "minutes": 0.0, "sessions": 0,
        }

    for e in bundle["experts"]:
        reg = e["reg"]
        info = par_tome.get(reg["tome"])
        if info is None:
            continue
        if reg["nominations"]:
            info["presentes_deux_sources"].append(reg)
        elif reg["nomination_annexe1"]:
            # annexe 1 : secretariat technique, hors tomes -> marque seulement si base perso
            info["en_base_absents_communiques"].append(reg)
        elif e["codes_annexe2"] or e["codes_base"]:
            info["en_base_absents_communiques"].append(reg)
        if e["jamais_connecte"]:
            info["jamais_connectes"].append(reg)
        if e["profil_incomplet"]:
            info["profil_incomplet"].append(reg)
        if e["sessions"] > 0 or e["minutes"] > 0:
            info["actifs"].append(reg)
        if reg["rattachement_incertain"]:
            info["rattachement_incertain"].append(reg)

    for n in bundle["nominations"]:
        if n["sans_compte"] and n["sous_commission_annexe"] != "SECRÉTARIAT TECHNIQUE":
            par_tome[n["tome"]]["nomines_absents_base"].append(n)

    for p in bundle["presidences"]:
        t = int(p["tome"])
        par_tome[t]["president_nom"] = p["president_enregistre"]
        par_tome[t]["president_email"] = p["email_president_si_non_suspect"]
        par_tome[t]["president_statut"] = p["statut_contact"]
        par_tome[t]["president_note"] = p["note"]
        par_tome[t]["president_id"] = p["expert_id"]

    for t, info in par_tome.items():
        for reg in info["actifs"]:
            info["minutes"] += reg["expert"]["minutes"]
            info["sessions"] += reg["expert"]["sessions"]
    return par_tome
