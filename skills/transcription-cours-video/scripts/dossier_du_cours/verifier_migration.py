"""Comparer un cours migré à ce qu'il était : fichiers, dates, diapos, champs de la fiche."""

from pathlib import Path

from dossier_du_cours.ancien_rangement import FICHE
from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.convertir_fiche import REMPLACEES, en_personnes, niveau_d_apres
from dossier_du_cours.faire_operations import Refus
from dossier_du_cours.journal_de_migration import changements, garde, lire_journal, place_apres
from dossier_du_cours.sauvegarder_petits_fichiers import ETATS
from socle.fichiers_de_donnees import lire_json

TEXTE = "texte-redige.md"


def champs_perdus(ancienne, fiche, exports, redige):
    """Les champs de l'ancienne fiche qui ne se retrouvent nulle part avec leur valeur."""
    en_listes = {k: en_personnes(ancienne[k]) for k in ("intervenants", "auteurs_support") if ancienne.get(k)}
    memes = {k: v for k, v in {**ancienne, **en_listes}.items() if k not in REMPLACEES}
    perdus = [k for k, v in memes.items() if k not in fiche or fiche[k] != v]
    attendus = {
        "pdf": (exports.get("pdf"), "oui" if ancienne.get("pdf") is True else ancienne.get("pdf")),
        "livres": (exports.get("livraisons"), ancienne.get("livres")),
        "intervenant": (fiche.get("intervenants"), en_personnes(ancienne.get("intervenant"))),
        "niveau": (fiche.get("niveau"), niveau_d_apres(ancienne, redige)),
    }
    if ancienne.get("intervenants"):
        del attendus["intervenant"]
    return perdus + [k for k, (trouve, attendu) in attendus.items() if (trouve or None) != (attendu or None)]


def images_perdues(c, journal):
    """[(chemin cité par diapos.json et absent, vrai s'il était là avant)]"""
    avant = {place_apres(journal, chemin) for chemin in journal["inventaire"]}
    cites = []
    for d in lire_json(c.diapos, []):
        cites += [d.get("image"), *((d.get("support") or {}).get(k) for k in ("capture", "image"))]
    return [(x, x in avant) for x in dict.fromkeys(cites) if x and not (c.dossier / x).exists()]


def verifier(dossier):
    """Rend (ce qui manque, ce qu'il faut savoir)."""
    c, journal = Chemins(Path(dossier).resolve()), lire_journal(dossier)
    if not c.fiche.exists():
        return ["migration coupée, à relancer" if journal else "pas migré"], []
    if not journal:
        return [], ["fait au nouveau rangement, sans migration"]
    faits = changements(c.dossier, journal)
    manques = [f"{quoi} : {chemin}" for chemin, quoi in faits if quoi != "ajouté"]
    savoir = [f"ajouté depuis : {chemin}" for chemin, quoi in faits if quoi == "ajouté"]
    perdues = images_perdues(c, journal)
    manques += [f"image citée, absente : {chemin}" for chemin, present_avant in perdues if present_avant]
    if n := sum(not present_avant for _, present_avant in perdues):
        savoir.append(f"images citées par diapos.json, déjà absentes avant : {n}")
    ancienne = lire_json(garde(journal, FICHE))
    redige = any(c.lots.glob("*.redige.md"))
    perdus = champs_perdus(ancienne, lire_json(c.fiche), lire_json(c.exports, {}), redige)
    manques += [f"champ de l'ancienne fiche, pas retrouvé : {k}" for k in perdus]
    liens = [op["ou"] for op in journal["operations"] if op["op"] == "lier"]
    savoir += [f"support pas gardé : {ou}" for ou in liens if not (c.dossier / ou).exists()]
    return manques, savoir


def etat_change(dossier, registre, etats):
    """(état d'avant, état d'aujourd'hui) des entrées du registre qui mènent à ce cours, quand ils diffèrent."""
    avant = lire_json(Path(lire_journal(dossier)["sauvegarde"]).parent / ETATS, {})
    idents = [i for i, x in registre.items() if Path(x["dossier"]).resolve() == Path(dossier).resolve()]
    return [(avant[i], etats[i]) for i in idents if i in avant and avant[i] != etats[i]]


def verifier_avec(registre, etats, comparer_texte):
    """La vérification complète d'un cours. `comparer_texte` vient de la phase qui sait assembler."""

    def tout_verifier(dossier):
        manques, savoir = verifier(dossier)
        journal = lire_journal(dossier)
        if journal and Chemins(dossier).fiche.exists():
            for avant, apres in etat_change(dossier, registre, etats):
                recule = apres != "✅" and avant != "🔴"
                (manques if recule else savoir).append(f"état dans la liste : {avant} avant, {apres} maintenant")
            ancien = next((x for x in (Path(dossier) / TEXTE, garde(journal, TEXTE)) if x.exists()), None)
            if ancien and (ecart := comparer_texte(dossier, ancien)):
                manques.append(ecart)
        if manques:
            raise Refus("\n  ".join(["la vérification a échoué", *manques, *savoir]))
        return savoir

    return tout_verifier
