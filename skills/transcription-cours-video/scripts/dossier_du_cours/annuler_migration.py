"""Remettre un cours comme il était avant sa migration, finie ou coupée."""

import shutil
from pathlib import Path

from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.faire_operations import Refus, defaire, remettre
from dossier_du_cours.journal_de_migration import changements, garde, inventaire, lire_journal
from dossier_du_cours.nettoyer_anciens_produits import remettre_anciens_produits
from socle.fichiers_de_donnees import nom_provisoire, provisoire_de, renommer


def mettre_a_l_abri(dossier, journal, chemins):
    """Ce qui a été fait depuis la migration va dans la sauvegarde. Une annulation reprise n'écrase pas la première."""
    base = Path(journal["sauvegarde"]) / "changes-depuis"
    for chemin in chemins:
        cible, n = base / chemin, 2
        while cible.exists():
            cible, n = (base / chemin).with_name(f"{n}-{Path(chemin).name}"), n + 1
        provisoire = provisoire_de(cible)
        shutil.copy2(dossier / chemin, provisoire)
        renommer(provisoire, cible)
    return base


def annuler(dossier, malgre_les_changements=False):
    """Rend ce qu'il faut signaler. Le journal part en dernier : coupée, l'annulation se relance."""
    c, journal = Chemins(Path(dossier).resolve()), lire_journal(dossier)
    nom_provisoire(c.journal_de_migration).unlink(missing_ok=True)  # coupée en écrivant le journal
    if not journal:
        return ["pas migré : rien à annuler"]
    faits, dire = changements(c.dossier, journal), []
    if faits and not malgre_les_changements:
        liste = "".join(f"\n    {quoi} : {chemin}" for chemin, quoi in faits)
        raise Refus(f"le cours a changé depuis sa migration :{liste}")
    changes = [chemin for chemin, quoi in faits if quoi == "changé"]
    # L'audio, la vidéo et les images n'ont pas de copie d'avant : la version actuelle reste en place.
    petits = [x for x in changes if x.endswith((".json", ".jsonl", ".md"))]
    if petits:
        dire.append(f"versions changées gardées dans {mettre_a_l_abri(c.dossier, journal, petits)}")

    dire += [x for op in reversed(journal["operations"]) if (x := defaire(c.dossier, journal, op))]
    remettre_anciens_produits(c.dossier, journal)
    for chemin in journal["inventaire"]:
        if (copie := garde(journal, chemin)).exists():
            remettre(copie, c.dossier / chemin)

    avant, apres = journal["inventaire"], inventaire(c.dossier)
    dire += [f"pas comme avant : {x}" for x in sorted({*avant, *apres}) if avant.get(x) != apres.get(x)]
    c.journal_de_migration.unlink()
    return dire
