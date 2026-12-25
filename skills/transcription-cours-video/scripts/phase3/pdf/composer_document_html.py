"""Le document HTML complet, fait du pivot et de ses images."""

from html import escape

from mise_en_forme.markdown_en_html import rendre
from phase3.markdown.composer_cours_redige import cours_redige
from phase3.markdown.tableau_des_corrections import tableau_corrections
from phase3.pdf.bas_de_page import pied
from phase3.pdf.fiche_technique_du_pdf import fiche
from phase3.pdf.notice_du_pdf import notice
from phase3.pdf.page_de_garde import garde
from phase3.pdf.sections_du_pdf import SECTIONS
from socle.chemins_du_skill import SKILL
from socle.fichiers_de_donnees import lire_json

ASSETS = SKILL / "assets" / "3-pdf"


def composer(pivot, dossier):
    """Document complet, en un seul fichier : images, style et icônes sont dedans. Celles des diapos sont lues dans
    `dossier`."""
    textes = {
        "resume": pivot["resume"],
        "texte-redige": cours_redige(pivot),
        "corrections": tableau_corrections(pivot["corrections"]),
    }
    encadres = {r["mot"]: r["genre"] for r in pivot["reperes"]}
    infos = {**pivot["cours"], **pivot["redaction"]}
    provisoire = pivot["etat"]["version"] == "provisoire"
    logo = pivot["fichiers"].get("image_de_l_organisme")
    sections, sommaire = [], []
    for nom, titre in SECTIONS.items():
        contenu, plan = rendre(textes[nom], dossier, nom, encadres)
        sections.append(f'<section class="contenu" id="{nom}"><h2 class="section">{titre}</h2>{contenu}</section>')
        sous_titres = plan if nom == "texte-redige" else ""
        sommaire.append(f'<li><a href="#{nom}"><b>{titre}</b></a>{sous_titres}</li>')
    sommaire.append('<li><a href="#notice"><b>Notice</b></a></li>')
    credits = lire_json(SKILL / "credits.json")
    style = (ASSETS / "mise-en-page.css").read_text(encoding="utf-8")
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{escape(infos["titre"])}</title>
<style>{style}{pied(infos, provisoire)}</style>
</head>
<body>
{garde(infos, logo and dossier / logo, provisoire)}
{fiche(infos, pivot, credits)}
<section class="sommaire"><h2 class="section">Sommaire</h2><ul>{"".join(sommaire)}</ul></section>
{"".join(sections)}
{notice(pivot, credits)}
</body>
</html>
"""
