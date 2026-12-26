"""Les marques du texte rédigé, les mêmes pour tous les profils : {{diapo N}}, ⚠, 🗣, encadré Écart."""

import re

MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")
ENCADRE_ECART = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Écart\*\*.*(?:\n.*\S.*)*", re.M)  # tout le paragraphe

# Mot en gras qui ouvre le paragraphe, classe CSS et nom de l'icône, sens donné en tête du texte rédigé.
ENCADRES_DU_MOTEUR = [
    {
        "mot": "Écart",
        "genre": "ecart",
        "sens": "<b>Écart</b> : différence possible entre l'oral et la diapo ou une source fiable.",
    },
]
LEGENDE_DOUTE = (
    "Encadré Écart qui finit par « Doute maintenu », ou ❓ dans le résumé : point resté incertain, "
    "à vérifier avant de s'en servir."
)
LEGENDE_ECART = (
    "Encadré Écart : ne vient pas du cours. Compare ce qui a été dit avec la diapo ou une source. Sa dernière ligne "
    "dit ce qui a été retenu, que le doute est maintenu, ou que personne n'a encore décidé."
)
REPERE_ORAL = ("🗣", "Dit à l'oral seulement. Sans ce signe : aussi sur la diapo.")
