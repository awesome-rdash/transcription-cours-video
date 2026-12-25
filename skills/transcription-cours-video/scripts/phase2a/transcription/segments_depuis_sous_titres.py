"""Prendre les sous-titres importés avec les sources comme transcription, sans lancer Whisper."""

import json
from datetime import datetime

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json, lire_jsonl


def prendre_sous_titres(dossier):
    """Vrai si la transcription vient de sous-titres. Une transcription déjà commencée reste la sienne."""
    chemins = chemins_du_cours(dossier)
    lignes = lire_jsonl(chemins.sous_titres)
    if not lignes or lire_json(chemins.transcription, {}).get("etat"):
        return False
    entete, *passages = lignes
    # La fiche en dernier : c'est elle qui dit « fini ». Une coupure avant se refait en relançant.
    ecrire(chemins.segments, "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages))
    mots = sum(len(p["texte"].split()) for p in passages)
    ecrire_json(
        chemins.transcription,
        {
            "etat": "fini",
            "modele": f"sous-titres {entete['origine']}",
            "langue": entete["langue"],
            "duree_audio": passages[-1]["fin"],
            "date": datetime.now().astimezone().isoformat(timespec="minutes"),
            "mots": mots,
        },
    )
    print(f"Fini : {len(passages)} passages, {mots} mots, pris dans les sous-titres {entete['origine']}.")
    return True
