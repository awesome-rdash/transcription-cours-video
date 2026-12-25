"""L'encadré Écart d'un point que personne n'a tranché, et sa place dans le texte du PDF.

Il n'est écrit ni dans les lots ni dans le pivot : une fois le point tranché, l'export suivant ne le fait plus.
"""

import re
from html import escape
from urllib.parse import quote

from mise_en_forme.mention_sans_decision import SANS_DECISION
from phase3.diapos_exportees.choisir_diapos_exportees import points_ouverts
from phase3.markdown.resumer_deuxieme_ecoute import resumer_ecoute
from socle.horodatages_affiches import hms

MOTS_EN_GRAS = 8  # au-delà, le gras ne montre plus la valeur qui diffère
DEBUTS = {"ecart": "à l'oral", "doute": "mal entendu"}


def encadrer_points(diapo, mot):
    """Le texte de la diapo, avec un encadré par point ouvert. `mot` : celui qui ouvre l'encadré, dans `reperes`."""
    if not (points := points_ouverts(diapo)):
        return diapo["texte"]
    blocs, places = re.split(r"\n\s*\n", diapo["texte"]) if diapo["texte"] else [""], {}
    for p in points:
        places.setdefault(placer(p, blocs, diapo["paroles"], mot), []).append(encadre(p, mot))
    return "\n\n".join(b for i, bloc in enumerate(blocs) for b in (bloc, *places.get(i, [])) if b)


def placer(point, blocs, paroles, mot):
    """Le rang du bloc que l'encadré suit : celui de sa marque ⚠, sinon celui de sa minute."""
    marque = f"[⚠ à vérifier, {hms(point['t'])}]"
    rang = next((i for i, b in enumerate(blocs) if marque in b), None)
    if rang is None:
        rang = le_plus_proche(point["entendu"], blocs, bloc_de_la_minute(point["t"], blocs, paroles))
    # Ni entre un titre et son texte, ni au milieu d'une liste, ni entre un paragraphe et son encadré.
    suite = re.compile(rf"\s|[-*+] |\d+[.)] |(?:🗣\ufe0f?\s*)?\*\*{re.escape(mot)}\*\*")
    while rang + 1 < len(blocs) and (blocs[rang].startswith("#") or suite.match(blocs[rang + 1])):
        rang += 1
    return rang


def bloc_de_la_minute(t, blocs, paroles):
    """Le texte suit l'oral : la part des mots dits jusqu'à `t` y donne la place. Hors des paroles : à la fin."""
    mots = [len(texte.split()) for _, _, texte in paroles]
    dits = sum(n for n, (debut, _, _) in zip(mots, paroles) if debut <= t)
    if dits:
        reste = dits / sum(mots) * sum(len(b.split()) for b in blocs)
        for rang, bloc in enumerate(blocs):
            reste -= len(bloc.split())
            if reste <= 0:
                return rang
    return len(blocs) - 1


def le_plus_proche(entendu, blocs, rang):
    """La minute se trompe souvent d'un paragraphe : de lui et ses voisins, celui qui reprend le plus de mots."""

    def mots(texte):
        return set(re.findall(r"\d+|\w{4,}", (texte or "").lower()))

    voisins = [r for r in (rang, rang - 1, rang + 1) if 0 <= r < len(blocs)]
    return max(voisins, key=lambda r: len(mots(entendu) & mots(blocs[r])))


def encadre(point, mot):
    entendu = echapper(" ".join((point["entendu"] or "").split()).rstrip(" ."))
    if entendu and len(entendu.split()) <= MOTS_EN_GRAS:
        entendu = f"**{entendu}**"
    lignes = [f"**{mot}** : {DEBUTS[point['type']]} : {entendu or 'passage à ' + hms(point['t'])}."]
    justification = [x for x in (point["justification"] or "").splitlines() if x.strip()]
    lignes += [ligne_sure(resumer_ecoute(x, point["entendu"])) for x in justification]
    lignes += map(ligne_de_source, point["sources"])
    if conseil := " ".join((point["recommandation"] or "").split()):
        lignes.append(f"Conseil : {gras_retabli(echapper(conseil))}")
    return "\n".join([*lignes, SANS_DECISION])


def ligne_de_source(source):
    titre = echapper(" ".join(source["titre"].split()))
    if lien := source.get("lien"):
        # Une parenthèse ou un espace couperait l'adresse.
        titre = f"[{titre}]({quote(lien, safe='/:?#@!$&+,;=%~')})"
    page = f", {echapper(source['page'])}" if source.get("page") else ""
    apport = " ".join((source.get("apport") or "").split()).rstrip(" .")
    return ligne_sans_marque(titre + page + (f" : {gras_retabli(echapper(apport))}" if apport else "") + ".")


def echapper(texte):
    """Ce qui vient des données reste du texte : ni HTML, ni Markdown."""
    return re.sub(r"([\\*_`\[\]|])", r"\\\1", escape(texte, quote=False))


def gras_retabli(texte):
    """L'agent met en gras la valeur qui diffère : ce gras-là est voulu, s'il est fermé."""
    return re.sub(r"\\\*\\\*(?=\S)((?:(?!\\\*).)+?)(?<=\S)\\\*\\\*", r"**\1**", texte)


def ligne_sans_marque(ligne):
    """Un début de ligne qui ferait une puce, une liste numérotée ou un titre."""
    ligne = re.sub(r"^(\d+)([.)])", r"\1\\\2", re.sub(r"^([-+#])", r"\\\1", ligne))
    return re.sub(r"^=", "&#61;", ligne)


def ligne_sure(texte):
    return ligne_sans_marque(gras_retabli(echapper(texte.strip())))
