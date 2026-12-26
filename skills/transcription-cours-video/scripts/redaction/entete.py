"""L'en-tête des fichiers produits : titre, intervenant, modèles, relecture."""

from cours.duree import duree_du_cours
from cours.extraits import origines
from cours.manques import manques
from cours.personnes import etiquette, intervenants, noms
from cours.relecture import relecture_humaine
from socle.temps import duree_fr

FIN_ENTETE = "\n---\n\n"


def entete(c, nature):
    infos, transcription, duree = c.infos, c.transcription, duree_du_cours(c)

    def ensemble(*morceaux, separateur=" "):
        return separateur.join(m for m in morceaux if m)

    modele = ensemble(transcription.get("logiciel"), transcription.get("modele"))
    redaction = ensemble(infos.get("redaction_modele"), infos.get("redaction_effort"))
    if nature == "Résumé":
        redaction = infos.get("resume_modele")  # Inconnu : pas de ligne, plutôt que le modèle du texte.
    orateurs = intervenants(infos)
    videos = [f"[{titre}]({lien}), {m}" if lien else f"{titre}, {m}" for titre, lien, m in origines(infos)]
    lignes = {
        "Titre": infos.get("titre"),
        etiquette("Intervenant", "Intervenants", orateurs): noms(orateurs),
        "Date de la vidéo": infos.get("date_video"),
        "Durée": duree_fr(duree) if duree else None,
        "Parties manquantes": manques(infos),
        "Page de la vidéo": infos.get("lien"),
        "Vidéos d'origine": " ; ".join(videos),
        "Transcription": ensemble((transcription.get("date") or "")[:10], modele, separateur=" · "),
        "Rédaction": redaction if nature != "Transcription brute" else None,
        "Relecture": relecture_humaine(infos) if nature != "Transcription brute" else None,
        "Partage": infos.get("partage"),
    }
    puces = "\n".join(f"- **{k}** : {v}" for k, v in lignes.items() if v)
    return f"# {nature} : {infos.get('titre')}\n\n{puces}\n{FIN_ENTETE}"
