"""L'en-tête des fichiers produits : titre, intervenant, modèles, relecture."""

from mise_en_forme.mention_relecture_humaine import relecture_humaine
from mise_en_forme.origines_des_extraits import origines
from mise_en_forme.personnes_du_cours import etiquette, intervenants, noms
from socle.horodatages_affiches import hms

FIN_ENTETE = "\n---\n\n"


def entete(infos, transcription, nature, raisons=()):
    """`raisons` : ce qui rend le cours encore provisoire."""

    def ensemble(*morceaux, separateur=" "):
        return separateur.join(m for m in morceaux if m)

    modele = ensemble(transcription.get("logiciel"), transcription.get("modele"))
    redaction = ensemble(infos.get("redaction_modele"), infos.get("redaction_effort"))
    if nature == "Résumé":
        redaction = infos.get("resume_modele")  # Inconnu : pas de ligne, plutôt que le modèle du texte.
    manques = infos.get("manques")
    if isinstance(manques, list):
        manques = " ; ".join(manques)
    orateurs = intervenants(infos)
    videos = [f"[{titre}]({lien}), {m}" if lien else f"{titre}, {m}" for titre, lien, m in origines(infos)]
    lignes = {
        "Titre": infos.get("titre"),
        "Version": raisons and f"provisoire ({' ; '.join(raisons)})",
        etiquette("Intervenant", "Intervenants", orateurs): noms(orateurs),
        "Date de la vidéo": infos.get("date_video"),
        "Durée": hms(infos["duree"]) if infos.get("duree") else None,
        "Parties manquantes": manques,
        "Page de la vidéo": infos.get("lien"),
        "Vidéos d'origine": " ; ".join(videos),
        "Transcription": ensemble((transcription.get("date") or "")[:10], modele, separateur=" · "),
        "Rédaction": redaction if nature != "Transcription brute" else None,
        "Relecture": relecture_humaine(infos) if nature != "Transcription brute" else None,
        "Partage": infos.get("partage"),
    }
    puces = "\n".join(f"- **{k}** : {v}" for k, v in lignes.items() if v)
    return f"# {nature} : {infos.get('titre')}\n\n{puces}\n{FIN_ENTETE}"
