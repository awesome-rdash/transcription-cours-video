"""La deuxième écoute par Whisper, en une ligne courte dans l'encadré d'un point ouvert."""

import re
import unicodedata

# Un modèle qui commente au lieu de citer n'a pas réécouté : sa ligne reste telle quelle.
LIGNE = re.compile(r"Relecture automatique \([^)]*\) : « (.+) »[ .]*")
MEME_CHOSE = "🎧 La deuxième écoute a entendu la même chose."
# Un signe compte autant qu'un mot : « > 5 » n'est pas « 5 ».
MOT = re.compile(r"\d+(?:[.,]\d+)*|\w+|[%°<>≤≥=+±/]|(?<![\w-])-(?=\d)")


def resumer_ecoute(ligne, entendu):
    """`ligne` : une ligne de la justification, rendue sans changement si ce n'est pas une deuxième écoute."""
    if not (m := LIGNE.fullmatch(ligne.strip())):
        return ligne
    return MEME_CHOSE if reprend(m[1], entendu or "") else f"🎧 Deuxième écoute : « {m[1]} »"


def reprend(seconde, premiere):
    """Tous les mots de la première, à la suite et dans l'ordre, sans compter majuscules ni ponctuation."""
    longue, courte = mots(seconde), mots(premiere)
    return bool(courte) and any(longue[i : i + len(courte)] == courte for i in range(len(longue)))


def mots(texte):
    return MOT.findall(unicodedata.normalize("NFC", texte).casefold())
