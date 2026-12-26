"""Les lots à rédiger : transcription-brute.md et travail/lots/NN.md."""

from mise_en_forme.entete_des_fichiers import entete
from mise_en_forme.titre_de_diapo import titre_diapo
from phase2a.lots.refuser_contenu_non_verifie import refuser_contenu_non_verifie
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire
from socle.horodatages_affiches import hms
from texte_de_travail.calculer_duree_du_cours import duree_du_cours
from texte_de_travail.passages_par_diapo import compter_mots

RESERVE_SUPPORT = " (diffère par endroits de ce qui était projeté : l'image fait foi)"


def en_lots(parties, mots_max):
    """Regroupe des parties entières, sans dépasser `mots_max` mots ni 15 diapos par lot."""
    lots, mots = [], 0
    for p in parties:
        n = compter_mots(p[1])
        if not lots or mots + n > mots_max or len(lots[-1]) >= 15:
            lots.append([])
            mots = 0
        lots[-1].append(p)
        mots += n
    return lots


def horodater(segments):
    return [f"[{hms(s['debut'])}] {s['texte']}" for s in segments]


def decrire_diapo(d):
    """Ce que le rédacteur doit savoir de la diapo avant de lire ce qui a été dit."""
    lignes = [f"## diapo {d['n']} · {hms(d['debut'])} · {d.get('titre') or 'sans titre'}"]
    if d.get("image"):
        lignes.append(f"image : {d['image']}")
    if s := d.get("support"):
        reserve = "" if s["pris"] == "page" else RESERVE_SUPPORT
        lignes.append(f"support : {s['fichier']}, page {s['page']}{reserve}")
    if d.get("texte"):
        lignes.append("texte de la diapo : " + " / ".join(x.strip() for x in d["texte"].splitlines() if x.strip()))
    return lignes


def ecrire_lots(c, mots_max):
    """Écrit transcription-brute.md, puis un fichier par lot à rédiger."""
    if c.transcription.get("etat") != "fini":
        erreur("transcription pas terminée : relancer la transcription du cours.")
    if any(f.exists() for f in c.morceaux("redige.md")):
        erreur("des lots sont déjà rédigés : un nouveau découpage les décalerait. Les déplacer d'abord.")
    refuser_contenu_non_verifie(c.infos)
    corps = "\n".join(f"## {titre_diapo(d)}\n\n" + "".join(f"{x}\n" for x in horodater(segs)) for d, segs in c.parties)
    ecrire(c.chemins.transcription_brute, entete(c.infos, c.transcription, duree_du_cours(c)) + corps)
    for f in c.lots:
        f.unlink()
    lots = en_lots(c.parties, mots_max)
    for n, lot in enumerate(lots, 1):
        lignes = [f"# Lot {n:02d} sur {len(lots):02d}", ""]
        for d, segs in lot:
            lignes += [*decrire_diapo(d), *horodater(segs), ""]
        ecrire(c.chemins.lots / f"{n:02d}.md", "\n".join(lignes))
    print(f"{len(lots)} lots, {len(c.parties)} diapos ou parties, {compter_mots(c.segments)} mots.")
