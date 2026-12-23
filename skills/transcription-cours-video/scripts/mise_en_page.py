"""HTML du PDF : page de garde, fiche technique, sommaire, résumé, texte rédigé, corrections.

Utilisé par pdf.py. Le style et les icônes sont dans assets/.
"""

import base64
import mimetypes
import re
from datetime import datetime
from html import escape
from pathlib import Path

from commun import SKILL, hms, lire_json
from parties import maintenus

ASSETS = SKILL / "assets"
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
# Fichier assemblé par parties.py, titre dans le PDF.
SECTIONS = {"resume": "Résumé", "texte-redige": "Texte rédigé", "corrections": "Corrections et décisions"}
# Mot en gras qui ouvre un paragraphe, classe CSS et nom de l'icône.
ENCADRES = {"Attention": "attention", "Important": "important", "À retenir": "retenir", "Doute": "doute"}


def composer(cours):
    """Document complet, en un seul fichier : images, style et icônes sont dedans."""
    infos = cours.infos
    sections, sommaire = [], []
    for nom, titre in SECTIONS.items():
        contenu, plan = rendre(corps(cours.dossier / f"{nom}.md"), cours.dossier, nom)
        sections.append(f'<section class="contenu" id="{nom}"><h2 class="section">{titre}</h2>{contenu}</section>')
        sous_titres = plan if nom == "texte-redige" else ""
        sommaire.append(f'<li><a href="#{nom}"><b>{titre}</b></a>{sous_titres}</li>')
    credits = lire_json(SKILL / "credits.json")
    style = (ASSETS / "document.css").read_text(encoding="utf-8")
    return f"""<!DOCTYPE html>
<html lang="{escape(infos.get("langue_document") or "fr")}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{escape(infos["titre"])}</title>
<style>{style}</style>
</head>
<body>
{garde(infos)}
{fiche(infos, cours.transcription, credits, cours.corrections())}
<section class="sommaire"><h2 class="section">Sommaire</h2><ul>{"".join(sommaire)}</ul></section>
{"".join(sections)}
</body>
</html>
"""


# Page de garde


def garde(infos):
    """Une information absente ne laisse ni ligne ni étiquette vide."""

    def champ(cle):
        return escape(str(infos.get(cle) or ""))

    def reunir(separateur, *morceaux):
        return separateur.join(m for m in morceaux if m)

    ue = reunir(" · ", f"UE {champ('ue_numero')}" if infos.get("ue_numero") else "", champ("ue_nom"))
    seance = reunir(" ", champ("type"), champ("numero"))
    faits = {
        "Intervenant": champ("intervenant"),
        "Année universitaire": champ("annee_universitaire"),
        "Semestre": champ("semestre"),
        "Date de la vidéo": escape(date_fr(infos.get("date_video")) or ""),
        "Durée": hms(infos["duree"]) if infos.get("duree") else "",
    }
    return f"""<div class="garde">
<div>
{logo(infos)}
<div class="organisme">{champ("organisme")}</div>
<div class="diplome">{reunir(" · ", champ("diplome"), champ("annee_etude"))}</div>
</div>
<div class="centre">
{f'<div class="ue">{ue}</div>' if ue else ""}
<h1>{champ("titre")}</h1>
{f'<div class="seance">{seance}</div>' if seance else ""}
</div>
<div class="bas">{"".join(f"<div><span>{k}</span><b>{v}</b></div>" for k, v in faits.items() if v)}</div>
</div>"""


def logo(infos):
    chemin = Path(infos["logo"]).expanduser() if infos.get("logo") else None
    return f'<img src="{integrer(chemin)}" alt="">' if chemin and chemin.is_file() else ""


# Fiche technique


def fiche(infos, transcription, credits, corrections):
    """D'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

    def info(cle):
        return texte(infos.get(cle))

    def releve(cle):
        return texte(transcription.get(cle))

    source = lien(infos.get("lien")) or texte(infos.get("fichier") and Path(infos["fichier"]).name)
    calcul = f"{transcription['calcul_s'] / 60:.0f} min" if transcription.get("calcul_s") else ""
    volume = f"{transcription['mots']} mots" if transcription.get("mots") else ""
    blocs = {
        "Source": {
            "Vidéo récupérée depuis": source,
            "Par": info("realise_par"),
            "Accès le": texte(date_fr(infos.get("date_acces"))),
            "Ressource associée": info("ressource"),
            "Parties manquantes": enumerer(infos.get("manques"), " ; "),
        },
        "Droits": {
            "Intervenant": info("intervenant"),
            "Auteurs du support": enumerer(infos.get("auteurs_support"), ", "),
            "Organisme": info("organisme"),
            "Accord": info("accord"),
            "Partage": info("partage") or "usage personnel, ne pas diffuser",
        },
        "Transcription audio": {
            "Mode": info("mode"),
            "Logiciel": releve("logiciel"),
            "Modèle": releve("modele"),
            "Langue": releve("langue"),
            "Machine": releve("materiel"),
            "Temps de calcul": calcul,
            "Faite le": texte(date_fr(transcription.get("date"))),
            "Volume": volume,
        },
        "Rédaction et résumé": {
            "Modèle d'IA": info("redaction_modele"),
            "Niveau d'effort": info("redaction_effort"),
            "Relecture complète": info("relecture_modele"),
        },
        "Vérification des doutes": {"Sources consultées": sources(corrections) or "aucune"},
        "Outil": {
            "Nom": texte(credits["outil"]),
            "Conçu par": texte(credits["auteur"]),
            "Version": texte(credits["version"]),
            "Licence": texte(credits["licence"]) + " (outil seulement, pas le contenu du cours)",
            "Code source": lien(credits["depot"]),
            "Ça vous aide ? Faites un don": lien(credits.get("don")),
        },
    }
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
{alerte(infos, corrections)}
{"".join(definitions(titre, lignes) for titre, lignes in blocs.items())}
<p class="avertissement">{texte(credits["avertissement"])}</p></section>"""


def alerte(infos, corrections):
    types = [c.get("type") for c in corrections]
    corrigees = types.count("correction")
    tranchees = types.count("doute") + types.count("ecart")
    juge = texte(infos.get("realise_par")) or "la personne qui a réalisé ce document"
    restants = len(maintenus(corrections))
    issue = f"tous tranchés par {juge}"
    if restants:
        issue = f"tranchés par {juge}, sauf {restants} doute(s) maintenu(s) et signalé(s) par {icone('doute')}"
    return f"""<div class="alerte">Texte produit par une IA à partir de l'enregistrement, non relu par l'intervenant.
{corrigees} correction(s) de la transcription.
{tranchees} incertitude(s) ou écart(s), {issue} : voir la fin du document.</div>"""


def sources(corrections):
    """Chaque source une seule fois, même citée pour plusieurs points ou plusieurs pages."""
    uniques = {}
    for s in (s for c in corrections for s in c.get("sources") or []):
        uniques[s["titre"]] = uniques.get(s["titre"]) or s.get("lien")
    return "<br>".join(lien(url, titre) for titre, url in uniques.items())


def definitions(titre, lignes):
    pleines = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in lignes.items() if v)
    return f"<h3>{titre}</h3><dl>{pleines}</dl>" if pleines else ""


# Contenu


def corps(fichier):
    """Texte sans l'en-tête, que la fiche technique remplace."""
    return fichier.read_text(encoding="utf-8").split("\n---\n", 1)[1]


def rendre(contenu, dossier, prefixe):
    """Markdown vers (HTML, plan des titres). `prefixe` évite deux ancres du même nom."""
    import markdown

    def ancre(titre, _separateur):
        return f"{prefixe}-" + re.sub(r"\W+", "-", titre.lower())

    def image(m):
        chemin = dossier / m[1]
        return f'src="{integrer(chemin)}"' if chemin.is_file() else m[0]

    # Markdown veut une ligne vide avant une liste ; le texte rédigé n'en met pas toujours.
    contenu = re.sub(r"(?m)^(?!\s*[-*|]|\s*\d+\.|\s*$)(.*)\n(?=[-*] )", r"\1\n\n", contenu)
    md = markdown.Markdown(
        extensions=["tables", "sane_lists", "toc"],
        extension_configs={"toc": {"slugify": ancre, "toc_depth": "2-3"}},
    )
    html = re.sub(r'src="(images/[^"]+)"', image, md.convert(contenu))
    return mettre_en_valeur(html), md.toc


def mettre_en_valeur(html):
    """Paragraphe qui s'ouvre par un mot d'ENCADRES en gras : encadré avec son icône. ❗ et ❓ : icône seule."""

    def encadre(m):
        oral, mot = m[1], m[2]
        classe = ENCADRES[mot]
        return f'<p class="encadre {classe}">{icone(classe)}{oral}<strong>{mot}</strong>'

    mots = "|".join(ENCADRES)
    html = re.sub(rf"<p>((?:🗣\ufe0f?\s*)?)<strong>(?:❗\ufe0f?\s*)?({mots})</strong>", encadre, html)
    html = re.sub("❓\ufe0f?", icone("doute"), html)
    return re.sub("❗\ufe0f?", icone("important"), html)


# Petits outils


def icone(nom):
    return (ASSETS / f"{nom}.svg").read_text(encoding="utf-8").strip()


def integrer(chemin):
    """Image dans le HTML : le fichier reste lisible où qu'on le déplace."""
    genre = mimetypes.guess_type(chemin.name)[0] or "image/png"
    return f"data:{genre};base64," + base64.b64encode(chemin.read_bytes()).decode()


def texte(valeur):
    return escape(str(valeur)) if valeur else ""


def enumerer(valeurs, separateur):
    """Une liste, ou un texte déjà écrit."""
    return texte(separateur.join(valeurs) if isinstance(valeurs, list) else valeurs)


def lien(url, titre=None):
    adresse, visible = escape(url or ""), escape(titre or url or "")
    return f'<a href="{adresse}">{visible}</a>' if re.match(r"https?://", url or "") else visible


def date_fr(valeur):
    """2026-12-22 ou 2026-12-22T23:40+01:00 ; tout autre texte est rendu tel quel."""
    try:
        d = datetime.fromisoformat(valeur)
    except (TypeError, ValueError):
        return valeur
    jour = f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"
    return jour if len(valeur) == 10 else f"{jour} à {d.hour} h {d.minute:02d}"
