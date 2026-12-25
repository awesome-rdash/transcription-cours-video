"""Les marques du texte rédigé, les mêmes pour tous les profils : {{diapo N}}, ⚠, 🗣, encadrés Doute et Écart."""

import re

from cours.parties import titre_diapo

MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")
ENCADRE_DOUTE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)
ENCADRE_ECART = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Écart\*\*.*(?:\n.*\S.*)*", re.M)  # tout le paragraphe

# Mot en gras qui ouvre le paragraphe, classe CSS et nom de l'icône, sens donné par la notice.
ENCADRES_DU_MOTEUR = [
    {"mot": "Doute", "genre": "doute", "sens": "<b>Doute</b> : à vérifier avant de s'en servir."},
    {"mot": "Écart", "genre": "ecart", "sens": "<b>Écart</b> : l'oral, une source, et ce qui est retenu."},
]
LEGENDE_DOUTE = "Encadré Doute, ou ❓ dans le résumé : point resté incertain, à vérifier avant de s'en servir."
LEGENDE_ECART = (
    "Encadré Écart : ne vient pas du cours. Compare l'oral à une source consultée, et dit ce qui a été retenu."
)
REPERE_ORAL = ("🗣", "Dit à l'oral seulement. Sans ce signe : aussi sur la diapo.")


def remplacer_marques(texte, diapos):
    """{{diapo N}} devient le titre de la diapo et son image."""
    par_n = {d["n"]: d for d in diapos}

    def bloc(m):
        d = par_n.get(int(m[1]))
        if d is None:
            raise ValueError(f"diapo {m[1]} inconnue")
        alt = re.sub(r"[\[\]]", "", d.get("titre") or f"Diapo {d['n']}")
        return f"### {titre_diapo(d)}" + (f"\n\n![{alt}]({d['image']})" if d.get("image") else "")

    return MARQUE.sub(bloc, texte)
