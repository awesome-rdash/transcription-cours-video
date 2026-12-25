"""Ce que la migration affiche : chaque cours, puis les totaux, puis ce qu'elle a laissé de côté."""

from collections import Counter

from dossier_du_cours.choisir_cours_a_migrer import laisses_de_cote
from dossier_du_cours.faire_operations import Refus
from dossier_du_cours.migrer_ancien_rangement import etat_de_migration
from dossier_du_cours.preparer_migration import preparer


def pour_chacun(dossiers, faire):
    """`faire` rend ce qu'il faut dire d'un cours. Un cours arrêté n'arrête pas les autres. Vrai si tous vont bien."""
    arretes = 0
    for dossier in dossiers:
        print(f"\n{dossier}")
        try:
            dire = faire(dossier) or ["fait"]
        except (Refus, OSError, ValueError, KeyError, SystemExit) as e:
            dire, arretes = [f"ARRÊTÉ : {e}"], arretes + 1
        print(*(f"  {ligne}" for ligne in dire), sep="\n", flush=True)
    print(f"\n{len(dossiers)} cours, dont {arretes} arrêté(s).")
    return not arretes


def simuler(dossiers, perimetre):
    """N'écrit rien. Vrai si aucun cours n'a de conflit."""
    totaux = Counter()

    def raconter(dossier):
        etat = etat_de_migration(dossier)
        totaux[etat] += 1
        if etat != "ancien":
            if etat == "introuvable":
                raise Refus("ce dossier n'est pas un cours")
            return ["déjà migré" if etat == "migré" else "migration coupée : « appliquer » la finira"]
        prevu = preparer(dossier, perimetre)
        totaux.update(op["op"] for op in prevu["operations"])
        if prevu["conflits"]:
            raise Refus("\n  ".join(["ce cours ne sera pas touché", *prevu["conflits"], *prevu["dire"]]))
        return prevu["dire"]

    if not perimetre:
        print("Aucun périmètre dans les réglages : les cours qui n'en ont pas n'en recevront pas (ou --perimetre).")
    bien = pour_chacun(dossiers, raconter)
    print("À faire : " + (", ".join(f"{nom} {n}" for nom, n in totaux.items()) or "rien"))
    return bien


def dire_les_laisses(presents, absents):
    for dossier in absents:
        print(f"Dans le registre, mais introuvable : {dossier}")
    laisses = laisses_de_cote(presents)
    if laisses is None:
        print("Anciens cours hors du registre : pas cherchés, les cours n'ont pas de dossier commun assez précis.")
    for dossier in laisses or []:
        print(f"Laissé, pas dans le registre (le nommer pour le migrer) : {dossier}")
