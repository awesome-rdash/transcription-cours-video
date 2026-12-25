"""Noter qu'une vidéo contient bien le cours que dit son titre."""

from dossier_du_cours.fiche_du_cours import completer
from dossier_du_cours.registre_des_cours import REGISTRE, cours_tires
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json
from texte_de_travail.contenu_du_cours import Cours


def confirmer(dossiers):
    """Tout ou rien : une vidéo qui ne peut pas être confirmée arrête la commande avant d'écrire."""
    videos = [Cours(d) for d in dossiers]
    for c in videos:
        if c.transcription.get("etat") != "fini":
            erreur(f"« {c.infos.get('titre')} » n'est pas transcrite : son contenu ne peut pas être vérifié.")
        if tires := cours_tires(c.infos, lire_json(REGISTRE, {})):
            erreur(f"« {c.infos.get('titre')} » est déjà répartie dans d'autres cours ({len(tires)}).")
    for c in videos:
        completer(c.dossier, {"contenu_verifie": True})
    return len(videos)
