"""Le nom de chaque fichier exporté et de son dossier : types, longueurs (references/formats/dossier-d-export.md)."""

import re
import unicodedata
from pathlib import Path

from phase3.dossier.demander_nom_court import donne_un_nom_court
from socle.console_du_script import erreur
from socle.nom_de_fichier_sur import couper

# {clé stable: (libellé, vrai si le fichier change quand la personne tranche)}. Ces libellés ne sont écrits qu'ici.
TYPES = {
    "donnees": ("Données du cours", False),
    "pdf": ("PDF transcrit", True),
    "cartes": ("Cours pour les cartes", False),
    "support": ("Support de cours", False),
    "documents": ("Document complémentaire", False),
    "texte_des_documents": ("Texte extrait des documents", False),
    "sous_titres": ("Sous-titres d'origine", False),
    "audio": ("Audio du cours", False),
    "video": ("Vidéo du cours", False),
}
PROVISOIRE = " (provisoire)"
CHEMIN_MAX, NOM_MAX = 259, 255  # Windows
NOM_COURT = 13  # « \ » et les 12 caractères du nom court : ce qu'un ancien programme ajoute au dossier
TITRE_MIN, DOSSIER_MIN = 40, 15
# Ce qui suit le préfixe, au plus long : tous les fichiers d'un cours ont ainsi le même préfixe.
RESERVE = max(len(f" - {libelle}{PROVISOIRE if change else ' 10'}.docx") for libelle, change in TYPES.values())


def propre(texte):
    """Accents composés, et sans ce que Windows refuse dans un nom."""
    texte = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", unicodedata.normalize("NFC", texte))
    return " ".join(texte.split()).rstrip(" .")


def nom_fichier(prefixe, cle, extension, rang=None, provisoire=False):
    libelle, change = TYPES[cle]
    return f"{prefixe} - {libelle}{f' {rang}' if rang else ''}{PROVISOIRE if provisoire and change else ''}{extension}"


def dossiers_du_cours(cours):
    """Les dossiers emboîtés, du périmètre au cours."""
    noms = [propre(n) for n in [cours.get("perimetre") or "", *(e["dossier"] for e in cours["arborescence"])]]
    return [n for n in noms if n]


def dossier_abrege(cours, parent, suffixe=""):
    """Le dossier du cours dans `parent`. Son nom, et non celui des fichiers, est coupé pour que le chemin tienne."""
    nom = dossiers_du_cours(cours)[-1]
    place = CHEMIN_MAX - RESERVE - len(prefixe_entier(cours)) - len(str(parent)) - 2 - len(suffixe)
    if len(nom) > place >= DOSSIER_MIN:
        nom = couper(nom, place - 1) + "…"
    return Path(parent) / (nom + suffixe)


def prefixe_entier(cours):
    noms = [propre(n) for n in [cours.get("perimetre") or "", *(e["fichier"] for e in cours["arborescence"])]]
    return " - ".join(n for n in noms if n)


def prefixe_du_dossier(cours, dossier):
    """Dans le dossier d'export, qui existe : rien n'est coupé si Windows donne un nom court à ce qui dépasse."""
    prefixe, dossier = prefixe_entier(cours), Path(dossier)
    if len(str(dossier)) + NOM_COURT > CHEMIN_MAX or len(prefixe) + RESERVE > NOM_MAX:
        erreur(
            f"nom d'export trop long : dossier de {len(str(dossier))} caractères ({CHEMIN_MAX - NOM_COURT} au plus), "
            f"fichiers jusqu'à {len(prefixe) + RESERVE} ({NOM_MAX} au plus). "
            "Il faut une racine des exports ou un titre plus courts."
        )
    if len(str(dossier)) + 1 + len(prefixe) + RESERVE <= CHEMIN_MAX:
        return prefixe
    if donne_un_nom_court(dossier / nom_fichier(prefixe, "donnees", ".json")):
        return prefixe
    return prefixe_abrege(cours, dossier)


def prefixe_abrege(cours, dossier):
    """Ailleurs, le chemin entier est limité : le titre est coupé, puis le nom de l'UE retiré. Rien d'autre."""
    place = CHEMIN_MAX - len(str(dossier)) - 1 - RESERVE
    entier, titre, ue = prefixe_entier(cours), propre(cours["titre"]), propre(cours.get("ue_nom") or "")
    sans_ue = entier.replace(f" {ue}", "", 1) if ue and cours.get("ue_numero") else entier
    for prefixe in (entier, sans_ue):
        if len(prefixe) <= place:
            return prefixe
        avant, _, apres = prefixe.rpartition(titre)
        coupe = couper(titre, max(place - len(avant) - len(apres) - 1, 0)) + "…"
        if len(coupe) >= TITRE_MIN:
            return avant + coupe + apres
    erreur(
        f"chemin trop long, même abrégé : dossier de {len(str(dossier))} caractères, nom de {len(sans_ue) + RESERVE} "
        f"avec son titre entier, {CHEMIN_MAX} au plus en tout. Il faut un dossier plus court."
    )
