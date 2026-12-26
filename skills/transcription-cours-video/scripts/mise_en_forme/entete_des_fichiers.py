"""L'en-tête de transcription-brute.md : titre, intervenant, vidéo, modèle."""

from mise_en_forme.origines_des_extraits import origines
from mise_en_forme.parties_manquantes import manques
from mise_en_forme.personnes_du_cours import etiquette, intervenants, noms
from socle.horodatages_affiches import duree_fr

FIN_ENTETE = "\n---\n\n"


def entete(infos, transcription, duree):
    """`duree` : celle du cours, en secondes, pas celle de l'enregistrement."""

    def ensemble(*morceaux, separateur=" "):
        return separateur.join(m for m in morceaux if m)

    modele = ensemble(transcription.get("logiciel"), transcription.get("modele"))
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
        "Partage": infos.get("partage"),
    }
    puces = "\n".join(f"- **{k}** : {v}" for k, v in lignes.items() if v)
    return f"# Transcription brute : {infos.get('titre')}\n\n{puces}\n{FIN_ENTETE}"
