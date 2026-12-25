"""Après la migration : le pivot d'un cours redonne-t-il le texte que l'ancien assemblage avait écrit ?"""

import re
import shutil
import tempfile
from pathlib import Path

from dossier_du_cours.chemins_du_cours import Chemins
from mise_en_forme.titre_de_diapo import titre_diapo
from phase2b.pivot.assembler_pivot import ecrire_pivot
from phase2b.pivot.numeroter_parties import sans_numero
from socle.fichiers_de_donnees import lire_json
from texte_de_travail.contenu_du_cours import Cours


def copie_legere(dossier, ou):
    """Les textes et les données. Le son, la vidéo et les images y sont vides : l'assemblage regarde s'ils existent."""

    def copier(source, cible):
        if Path(source).suffix in (".json", ".jsonl", ".md"):
            shutil.copyfile(source, cible)
        else:
            Path(cible).touch()

    c = Chemins(ou)
    ou.mkdir()
    shutil.copyfile(Chemins(dossier).fiche, c.fiche)
    for source, cible in ((x, Path(ou) / x.name) for x in (d for d in Path(dossier).iterdir() if d.is_dir())):
        shutil.copytree(source, cible, copy_function=copier)
    return ou


def texte_du_pivot(pivot):
    """Dans la forme de l'ancien texte-redige.md, sans son en-tête ni sa légende."""
    morceaux = []
    for d in pivot["diapos"]:
        morceaux += [*(sans_numero(f"## {t}") for t in d["parties"]), f"### {titre_diapo(d)}"]
        if d["image"]:
            titre = re.sub(r"[][]", "", d["titre"] or f"Diapo {d['n']}")
            morceaux.append(f"![{titre}]({d['image']})")
        if d["texte"]:
            morceaux.append(sans_numero(d["texte"]))
    return "\n\n".join(morceaux)


def comparer_texte(dossier, ancien):
    """Rend ce qui ne va pas, ou None. Rien n'est écrit dans le cours."""
    avant = Path(ancien).read_text(encoding="utf-8-sig").partition("\n---\n")[2]
    titre = re.search(r"^##", avant, re.M)
    with tempfile.TemporaryDirectory() as tmp:
        copie = copie_legere(dossier, Path(tmp) / "cours")
        if raison := ecrire_pivot(Cours(copie)):
            return f"le pivot ne s'assemble pas : {raison}"
        apres = texte_du_pivot(lire_json(Chemins(copie).pivot))
    if not titre or avant[titre.start() :].strip("\n") != apres:
        return f"le texte du pivot n'est pas celui de {Path(ancien).name}"
    return None
