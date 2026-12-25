"""Les fichiers du cours que le pivot désigne, posés dans le dossier d'export : liens physiques ou copies."""

from pathlib import Path

from phase3.dossier.nommer_fichiers_export import nom_fichier
from socle.fichiers_de_donnees import copier, lier

LOURDS = ("audio", "video")
AVEC_NOM_D_ORIGINE = ("support", "documents", "sous_titres")
ENTREES = (*AVEC_NOM_D_ORIGINE, "texte_des_documents", "transcription", *LOURDS)


def poser_entrees(source, entrees, dossier, prefixe, liens=True, copier_la_video=False):
    """Rend ce qui est posé, sous les mêmes clés qu'`entrees`. Un lien est le même fichier : ne jamais l'ouvrir en
    écriture."""

    def poser(cle, relatif, rang):
        origine = source / relatif
        if not origine.exists():
            return {"absent": "retiré du dossier du cours"}
        nom = nom_fichier(prefixe, cle, Path(relatif).suffix, rang)
        if not (cle in LOURDS and liens and lier(origine, dossier / nom)):
            if cle == "video" and not copier_la_video:
                return {"absent": "ce disque ne permet pas de lien, et une copie prendrait autant de place"}
            copier(origine, dossier / nom)
        return {"nom": nom, **({"nom_d_origine": Path(relatif).name} if cle in AVEC_NOM_D_ORIGINE else {})}

    poses = {}
    for cle, valeur in ((c, v) for c, v in entrees.items() if c in ENTREES):
        if isinstance(valeur, list):
            poses[cle] = [poser(cle, f, rang if len(valeur) > 1 else None) for rang, f in enumerate(valeur, 1)]
        else:
            poses[cle] = poser(cle, valeur, None)
    return poses
