"""<cours>/migration.json : ce que la migration a prévu pour ce cours, ses fichiers d'avant, et où est sa sauvegarde.

{"sauvegarde": dossier, "operations": [...], "inventaire": {chemin: [taille, date]}, "anciens_produits": [noms]}
Écrit avant la première opération. Une opération est une de celles de faire_operations.py.
"""

import filecmp
import os
from pathlib import Path, PurePosixPath

from dossier_du_cours.chemins_du_cours import Chemins
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json, nom_provisoire


def inventaire(dossier):
    """Chaque fichier du cours, sans le journal ni ce qu'il en reste d'une écriture coupée."""
    dossier, tailles = Path(dossier), {}
    journal = Chemins(dossier).journal_de_migration
    a_part = {journal.name, nom_provisoire(journal).name}
    for ici, _, noms in os.walk(dossier):
        for f in (Path(ici) / nom for nom in noms):
            chemin = f.relative_to(dossier).as_posix()
            if chemin not in a_part:
                infos = f.stat()
                tailles[chemin] = [infos.st_size, infos.st_mtime_ns]
    return dict(sorted(tailles.items()))


def lire_journal(dossier):
    """None si ce cours n'a pas été migré."""
    journal = lire_json(Chemins(dossier).journal_de_migration)
    if journal and not Path(journal["sauvegarde"]).is_dir():
        erreur(f"sauvegarde introuvable : {journal['sauvegarde']}. Rien n'est fait pour {dossier}.")
    return journal


def garde(journal, chemin):
    """Où est ce fichier dans la sauvegarde : petit fichier copié avant, ou ancien produit rangé ensuite."""
    produit = Path(journal["sauvegarde"]) / "anciens-produits" / chemin
    return produit if chemin in journal.get("anciens_produits", []) else Path(journal["sauvegarde"]) / "avant" / chemin


def place_apres(journal, chemin):
    """Où la migration a mis un fichier d'avant."""
    for op in journal["operations"]:
        if op["op"] == "deplacer" and (chemin == op["de"] or chemin.startswith(op["de"] + "/")):
            return op["vers"] + chemin.removeprefix(op["de"])
    return chemin


def changements(dossier, journal):
    """[(chemin, « disparu », « changé » ou « ajouté »)] depuis la migration, qu'elle soit finie ou coupée."""
    dossier, presents = Path(dossier), inventaire(dossier)
    retires = {op["ou"] for op in journal["operations"] if op["op"] == "retirer"}
    vus, trouves = set(), []
    for chemin, (taille, date) in journal["inventaire"].items():
        places = [p for p in dict.fromkeys((chemin, place_apres(journal, chemin))) if p in presents]
        vus.update(places)
        copie = garde(journal, chemin)
        if not places:
            if chemin not in retires and not (chemin in journal.get("anciens_produits", []) and copie.exists()):
                trouves.append((place_apres(journal, chemin), "disparu"))
        elif presents[places[0]] != [taille, date] and not (copie.exists() and memes(copie, dossier / places[0])):
            trouves.append((places[0], "changé"))
    for op in journal["operations"]:
        if op["op"] in ("ecrire", "lier"):
            vus.add(op["ou"])
        if op["op"] == "ecrire" and op["ou"] in presents and (dossier / op["ou"]).read_bytes() != op["texte"].encode():
            trouves.append((op["ou"], "changé"))
    # Une écriture coupée, ici ou en annulant, laisse un « .tmp » à côté du vrai nom.
    connus = {*journal["inventaire"], *(op["ou"] for op in journal["operations"] if "ou" in op)}
    vus |= {str(nom_provisoire(PurePosixPath(chemin))) for chemin in connus}
    return trouves + [(chemin, "ajouté") for chemin in presents if chemin not in vus]


def memes(a, b):
    return filecmp.cmp(a, b, shallow=False)
