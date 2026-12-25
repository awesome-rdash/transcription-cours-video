"""Réécoute des points à trancher."""

from phase2a.transcription.lire_audio_pour_whisper import HZ, lire_audio
from phase2a.transcription.modele_whisper import charger_modele, modele_present, options
from phase2a.transcription.recouper_en_phrases import en_phrases
from socle.console_du_script import erreur
from socle.horodatages_affiches import hms
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.corrections_jsonl import a_lever

AVANT, APRES = 10, 20  # secondes réécoutées autour d'un point : Whisper lit 30 s à la fois


def relire(dossier, etat, appareil, reglages, moments):
    """Réécoute 30 s autour de chaque point : un autre découpage change souvent ce qui est reconnu."""
    c = Cours(dossier)
    moments = moments or sorted({x["t"] for x in a_lever(c)})
    if not moments:
        print("Aucun point à réécouter.")
        return
    if not modele_present(etat["modele"]):
        erreur(f"modèle {etat['modele']} absent de cette machine : demander l'accord avant de le télécharger.")
    audio = lire_audio(dossier)
    if max(moments) >= len(audio) / HZ:
        erreur(f"{hms(max(moments))} dépasse la fin de l'audio.")

    def reconnaitre(modele, t):
        debut = max(t - AVANT, 0)
        # Un seul lot à la fois : large-v3 manque de mémoire au-delà sur une carte de 2 Go.
        reglage = {**options(etat, reglages), "batch_size": 1}
        passages, _ = modele.transcribe(audio[int(debut * HZ) : int((t + APRES) * HZ)], **reglage)
        return [f"[{hms(debut + p.start)}] {p.text.strip()}" for p in en_phrases(passages)]

    modele = None
    for t in moments:
        try:
            modele = modele or charger_modele(etat["modele"], appareil, reglages)
            lignes = reconnaitre(modele, t)
        except Exception as e:
            if appareil == "cpu":
                raise
            print(f"Carte graphique abandonnée ({e}). Suite sur processeur.", flush=True)
            appareil = "cpu"
            modele = charger_modele(etat["modele"], appareil, reglages)
            lignes = reconnaitre(modele, t)
        print(f"\n## {hms(t)}\nPremière lecture :")
        for s in c.segments:
            if s["fin"] > t - AVANT and s["debut"] < t + APRES:
                print(f"[{hms(s['debut'])}] {s['texte']}")
        print(f"Relecture par {etat['modele']} :", *(lignes or ["(aucune parole reconnue)"]), sep="\n", flush=True)
