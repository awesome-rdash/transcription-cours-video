"""Le contenu : Markdown vers HTML, encadrés, icônes et images."""

import base64
import mimetypes
import re

from socle.chemins_du_skill import SKILL

ASSETS = SKILL / "assets" / "icones"


def source_integree(chemin):
    return f'src="{integrer(chemin)}"'


def rendre(contenu, dossier, prefixe, encadres, balise=source_integree):
    """Markdown vers (HTML, plan des titres). `prefixe` évite deux ancres du même nom, `encadres` : {mot: classe},
    `balise` : les attributs de <img>, d'après le chemin de l'image."""
    import markdown

    def ancre(titre, _separateur):
        return f"{prefixe}-" + re.sub(r"\W+", "-", titre.lower())

    def image(m):
        chemin = dossier / m[1]
        return balise(chemin) if chemin.is_file() else m[0]

    # Markdown veut une ligne vide avant une liste ; le texte rédigé n'en met pas toujours.
    contenu = re.sub(r"(?m)^(?!\s*[-*|]|\s*\d+\.|\s*$)(.*)\n(?=[-*] )", r"\1\n\n", contenu)
    md = markdown.Markdown(
        extensions=["tables", "sane_lists", "toc"],
        extension_configs={"toc": {"slugify": ancre, "toc_depth": "2-3"}},
    )
    html = re.sub(r'src="(images/[^"]+)"', image, md.convert(contenu))
    return mettre_en_valeur(html, encadres), md.toc


def mettre_en_valeur(html, encadres):
    """Paragraphe qui s'ouvre en gras par un mot d'`encadres` : encadré avec son icône.
    ❗, ❓ et 🎧 : icône seule."""

    def encadre(m):
        oral, mot = m[1], m[2]
        classe = encadres[mot]
        return f'<p class="encadre {classe}">{icone(classe)}{oral}<strong>{mot}</strong>'

    mots = "|".join(encadres)
    html = re.sub(rf"<p>((?:🗣\ufe0f?\s*)?)<strong>(?:❗\ufe0f?\s*)?({mots})</strong>", encadre, html)
    html = re.sub(r"\n(<strong>Réponse</strong>)", r"<br>\1", html)
    # Écart : l'oral, la source et le choix, chacun sur sa ligne.
    html = re.sub(r'<p class="encadre ecart">.*?</p>', lambda m: re.sub(r"(<br />)?\n", "<br>", m[0]), html, flags=re.S)
    html = re.sub("❓\ufe0f?", icone("doute"), html)
    html = html.replace("🎧", icone("ecoute"))
    return re.sub("❗\ufe0f?", icone("important"), html)


def icone(nom):
    return (ASSETS / f"{nom}.svg").read_text(encoding="utf-8").strip()


def integrer(chemin):
    """Image dans le HTML : le fichier reste lisible où qu'on le déplace."""
    genre = mimetypes.guess_type(chemin.name)[0] or "image/png"
    return f"data:{genre};base64," + base64.b64encode(chemin.read_bytes()).decode()
