"""Ce qu'un export d'avant a posé dans un dossier, lu dans ses « Données du cours »."""

from phase3.dossier.nommer_fichiers_export import nom_fichier
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json


def donnees_presentes(dossier):
    """{fichier: contenu} de tout cours exporté ici, le plus récent en dernier."""
    trouves = sorted(dossier.glob("*" + nom_fichier("", "donnees", ".json")), key=lambda f: f.stat().st_mtime)
    return {f: lire_json(f) for f in trouves}


def donnees_du_cours(dossier, ident):
    """Celles de ce cours. Il y en a deux si un export a été coupé après un nouveau titre."""
    return {f: d for f, d in donnees_presentes(dossier).items() if d.get("id") == ident}


def dans_le_dossier(dossier, nom):
    """La liste est un fichier que n'importe qui peut modifier : elle ne doit rien désigner d'autre que ce dossier."""
    if dossier.resolve() not in (dossier / nom).resolve().parents:
        erreur(f"« {nom} » sort du dossier d'export {dossier} : corriger ses données, rien n'est retiré.")
    return dossier / nom


def noms_listes(fichiers):
    entrees = [e for v in fichiers.values() for e in (v if isinstance(v, list) else [v])]
    return [e["nom"] for e in entrees if isinstance(e, dict) and e.get("nom")]


def images_du_pivot(pivot):
    images = [d["image"] for d in pivot["diapos"]] + [pivot["fichiers"].get("image_de_l_organisme")]
    return [i for i in images if i]


def fichiers_poses(dossier, ident):
    """Tout ce que les exports d'avant ont écrit ici, et rien de ce que la personne y a mis."""
    poses = set()
    for f, d in donnees_du_cours(dossier, ident).items():
        poses |= {f, *(dans_le_dossier(dossier, n) for n in noms_listes(d["fichiers"]) + images_du_pivot(d))}
    return poses


def pdf_a_jour(dossier, ident, pivot):
    """(PDF, protégé) déjà exporté. None s'il n'y en a pas, ou s'il est plus ancien que `pivot`, le fichier."""
    for d in reversed(donnees_du_cours(dossier, ident).values()):
        note = d["fichiers"].get("pdf")
        pdf = dans_le_dossier(dossier, note["nom"]) if note else None
        if pdf and pdf.exists():
            if pdf.stat().st_mtime >= pivot.stat().st_mtime:
                return pdf, note["protege"]
            print("Le PDF exporté est plus ancien que les données du cours : il n'est pas repris, le refaire.")
            return None
    return None
