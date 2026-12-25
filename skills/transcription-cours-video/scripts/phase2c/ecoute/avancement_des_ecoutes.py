"""Où en est l'écoute de chaque cours du registre : ce qui attend la personne, ce qui attend Claude."""

import hashlib
from functools import lru_cache
from pathlib import Path

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.registre_des_cours import REGISTRE
from phase2c.ecoute.etat_ecoute_json import lire_etat
from phase2c.ecoute.reporter_retours_ecoute import retours_a_integrer
from socle.fichiers_de_donnees import lire_json
from socle.horodatages_affiches import hms
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.corrections_jsonl import a_lever

A_ECOUTER, EN_COURS, A_REPRENDRE, FAIT = "a_ecouter", "en_cours", "a_reprendre", "fait"


def repere(dossier):
    """Adresse d'un cours dans la page d'accueil, la même d'un lancement à l'autre."""
    return hashlib.sha256(str(dossier).encode()).hexdigest()[:12]


def statut_ecoute(c, etat):
    ecoutees = len(etat["ecoutees"])
    notees = (c.infos.get("relecture_humaine") or {}).get("ecoutees", 0)
    en_attente = bool(etat["blocs"] or etat["reponses"] or etat["notes"] or ecoutees != notees)
    if en_attente:
        return A_REPRENDRE if etat["fini"] else EN_COURS
    if retours_a_integrer(c):
        return A_REPRENDRE
    if etat["fini"]:
        return FAIT
    return EN_COURS if etat["position"] else A_ECOUTER


def pret(dossier):
    """Relu par Opus, assemblé, et avec son audio."""
    chemins = chemins_du_cours(dossier)
    return bool(lire_json(chemins.fiche, {}).get("relecture_modele") and chemins.pivot.exists() and chemins.audios())


def suivre(dossier):
    """Relu seulement si le cours a changé : la liste se recharge souvent, et le semestre entier est long à lire."""
    c = chemins_du_cours(dossier)
    fichiers = (c.fiche, c.ecoute, c.pivot)
    return lire_suivi(dossier, tuple(f.stat().st_mtime_ns if f.exists() else 0 for f in fichiers))


@lru_cache(maxsize=None)
def lire_suivi(dossier, _modifies):
    c = Cours(dossier)
    etat, ouverts = lire_etat(c), len(a_lever(c))
    return {
        "id": repere(dossier),
        "dossier": str(dossier),
        "statut": statut_ecoute(c, etat),
        "ecoutees": len(etat["ecoutees"]),
        "diapos": len(c.diapos),
        "points": ouverts,
        "reponses": len(etat["reponses"]),
        "position": hms(etat["position"]) if etat["position"] else "",
        **{k: str(c.infos.get(k) or "") for k in ("titre", "semestre", "ue_numero", "ue_nom", "type", "numero")},
    }


def nombres(texte):
    """2.11 après 2.2 ; un texte sans nombre passe à la fin."""
    return [int(x) if x.isdigit() else 999 for x in texte.split(".")]


def dossiers():
    """{repère: dossier} de tous les cours du registre, prêts ou non."""
    return {repere(d): d for d in (Path(x["dossier"]) for x in lire_json(REGISTRE, {}).values())}


def tous_les_cours():
    """Les cours prêts à écouter, par semestre, UE et numéro. Un cours illisible ne cache pas les autres."""
    suivis = []
    for dossier in dossiers().values():
        try:
            if pret(dossier):
                suivis.append(suivre(dossier))
        except (OSError, ValueError, KeyError, SystemExit) as e:
            print(f"Cours laissé de côté, {dossier} : {e}", flush=True)
    return sorted(suivis, key=lambda x: (*(nombres(x[k]) for k in ("semestre", "ue_numero", "numero")), x["titre"]))


def afficher():
    """Pour Claude : ce qu'il peut reprendre, et ce que la personne n'a pas fini."""
    cours = tous_les_cours()
    for statut, titre in ((A_REPRENDRE, "FINIS, À REPRENDRE"), (EN_COURS, "EN COURS D'ÉCOUTE, NE PAS TOUCHER")):
        choisis = [x for x in cours if x["statut"] == statut]
        print(f"{titre} : {len(choisis)}")
        for x in choisis:
            detail = (
                f"{x['ecoutees']} diapo(s) sur {x['diapos']}, {x['reponses']} réponse(s) sur {x['points']} point(s)"
            )
            print(f"- {x['titre']} ({detail})\n  {x['dossier']}")
        print()
    restants = sum(x["statut"] == A_ECOUTER for x in cours)
    print(f"Pas encore ouverts : {restants}. Déjà repris : {sum(x['statut'] == FAIT for x in cours)}.")
