"""Le profil de règles d'un cours, lu dans regles/<profil>/profil.json : encadrés, légendes, seuils des contrôles."""

from functools import cache

from dossier_du_cours.dossier_des_regles import dossier_des_regles
from socle.fichiers_de_donnees import lire_json
from texte_de_travail.marques_du_texte import ENCADRES_DU_MOTEUR, REPERE_ORAL


class Profil:
    """Les règles du profil, et ce que le moteur y ajoute pour tous : Écart et 🗣."""

    def __init__(self, dossier):
        donnees = lire_json(dossier / "profil.json")
        siens = donnees["encadres"]
        # L'ordre est celui de la notice.
        tous = [e for e in siens if not e.get("apres_ecart")] + ENCADRES_DU_MOTEUR
        tous += [e for e in siens if e.get("apres_ecart")]
        self.tous_les_encadres = tous
        self.encadres = {e["mot"]: e["genre"] for e in tous}
        self.repere_oral = REPERE_ORAL
        self.dits_par_nature = [e["mot"] for e in siens if e.get("dit_par_nature")]
        self.gras = donnees["gras"]
        self.legendes = donnees["legendes"]
        self.a_savoir = donnees["a_savoir"]
        self.seuils = donnees["seuils"]


# La page d'écoute le demande pour chaque paragraphe.
lire_profil = cache(Profil)


def profil_du_cours(infos):
    return lire_profil(dossier_des_regles(infos))
