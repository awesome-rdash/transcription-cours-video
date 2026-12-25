"""Ce que la migration fera d'un cours, sans rien écrire : ses opérations, ses conflits, ce qu'il faut en dire."""

import json
import os
from pathlib import Path

from dossier_du_cours.ancien_rangement import (
    DIAPOS,
    FICHE,
    TRAVAIL,
    a_deplacer,
    inconnus,
    lire_ancienne_fiche,
    par_sorte,
)
from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.convertir_fiche import convertir
from dossier_du_cours.fiche_du_cours import refuser_fiche_fausse
from dossier_du_cours.retours_en_attente import ecoute_en_attente
from dossier_du_cours.retrouver_supports import retrouver
from socle.fichiers_de_donnees import lire_json


def en_json(donnees):
    return json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"


def diapos_converties(c):
    """Le texte de diapos.json avec ses nouveaux chemins, ou None s'il n'y a rien à y changer."""
    diapos, change = lire_json(c.dossier / DIAPOS, []), False
    for support in (d["support"] for d in diapos if d.get("support")):
        for champ in ("capture", "image"):
            if (chemin := support.get(champ) or "").startswith(f"{TRAVAIL}/"):
                support[champ], change = f"{c.relatif(c.sources)}/{chemin.removeprefix(f'{TRAVAIL}/')}", True
    return en_json(diapos) if change else None


def liens_vers_les_originaux(c, trouves):
    for sorte, nom, fichier in trouves:
        if fichier:
            yield {"op": "lier", "source": str(fichier.resolve()), "ou": f"{c.relatif(c.sources)}/{sorte}/{nom}"}


def operations(c, fiche, exports, trouves):
    """Dans l'ordre. fiche.json en dernier : tant qu'elle manque, tous les autres scripts refusent le cours."""
    sources, diapos = c.relatif(c.sources), diapos_converties(c)
    liens = list(liens_vers_les_originaux(c, trouves))
    dossiers = [sources, *dict.fromkeys(x["ou"].rpartition("/")[0] for x in liens)]
    yield from ({"op": "creer", "ou": d} for d in dossiers if not (c.dossier / d).exists())
    for nom in a_deplacer(c.dossier):
        if diapos is None or f"{TRAVAIL}/{nom}" != DIAPOS:
            yield {"op": "deplacer", "de": f"{TRAVAIL}/{nom}", "vers": f"{sources}/{nom}"}
    if diapos is not None:
        yield {"op": "ecrire", "ou": c.relatif(c.diapos), "texte": diapos}
        yield {"op": "retirer", "ou": DIAPOS}
    if exports and not c.exports.exists():
        yield {"op": "ecrire", "ou": c.relatif(c.exports), "texte": en_json(exports)}
    yield from liens
    yield {"op": "retirer", "ou": FICHE}
    yield {"op": "ecrire", "ou": c.relatif(c.fiche), "texte": en_json(fiche)}


def preparer(dossier, perimetre=None):
    """{"operations", "conflits", "dire"}. Un seul conflit empêche tout le cours."""
    c = Chemins(Path(dossier).resolve())
    infos = lire_ancienne_fiche(c.dossier)
    redige = any(c.lots.glob("*.redige.md"))
    fiche, exports = convertir(infos, redige, perimetre)
    trouves, endroits = retrouver(c.dossier, infos)
    prevues = list(operations(c, fiche, exports, trouves))

    cibles = [x.get("vers") or x["ou"] for x in prevues if x["op"] not in ("creer", "retirer")]
    conflits = [f"existe déjà : {cible}" for cible in cibles if os.path.lexists(c.dossier / cible)]
    if ecoute_en_attente(c.dossier):
        conflits.append("retours d'écoute pas reportés : les reprendre d'abord, avec la version qui a servi à écouter")
    try:
        refuser_fiche_fausse(fiche)
    except SystemExit as e:
        conflits.append(str(e))

    ailleurs = [x for x in prevues if x["op"] == "deplacer"]
    dire = [
        f"niveau {fiche['niveau']}, périmètre {fiche.get('perimetre') or 'aucun'}",
        f"vers sources/ : {par_sorte(x['de'].removeprefix(f'{TRAVAIL}/') for x in ailleurs) or 'rien'}",
        f"récrits : {', '.join(x['ou'] for x in prevues if x['op'] == 'ecrire')}",
    ]
    dire += [f"lien vers {x['source']} : {x['ou']}" for x in prevues if x["op"] == "lier"]
    if perdus := [nom for _, nom, fichier in trouves if not fichier]:
        dire.append(f"PAS RETROUVÉ, ou plusieurs du même nom : {', '.join(perdus)}")
        dire.append(f"    cherché dans : {' ; '.join(map(str, endroits))}")
    if infos.get("intervenant") and infos.get("intervenants"):
        dire.append(f"« intervenant » laissé, « intervenants » est déjà rempli : {infos['intervenant']}")
    if c.exports.exists() and any(lire_json(c.exports).get(k) != v for k, v in exports.items()):
        dire.append("exports.json existe déjà, gardé tel quel : « pdf » et « livres » de l'ancienne fiche n'y vont pas")
    if autres := inconnus(c.dossier):
        dire.append("laissés en place : " + par_sorte(autres))
    return {"operations": prevues, "conflits": conflits, "dire": dire}
