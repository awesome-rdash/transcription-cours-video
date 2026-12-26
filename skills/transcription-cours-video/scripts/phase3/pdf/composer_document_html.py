"""Le document HTML complet, fait du pivot et de ses images."""

import base64
import hashlib
from html import escape

from mise_en_forme.markdown_en_html import rendre
from phase3.markdown.composer_cours_redige import cours_redige
from phase3.markdown.tableau_des_corrections import tableau_corrections
from phase3.pdf.bas_de_page import pied
from phase3.pdf.fiche_technique_du_pdf import fiche
from phase3.pdf.images_du_pdf import balise
from phase3.pdf.legende_des_reperes import legende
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
    credits = lire_json(SKILL / "credits.json")
    sections, sommaire, page_de_garde = [], [], ""
    for nom, titre in SECTIONS.items():
        contenu, plan = rendre(textes[nom], dossier, nom, encadres, balise)
        reperes = sous_titres = ""
        if nom == "texte-redige":
            reperes, sous_titres = legende(pivot), plan
            page_de_garde = garde(infos, logo and dossier / logo, contenu, provisoire)
        tete = f'<h2 class="section">{titre}</h2>{reperes}'
        sections.append(f'<section class="contenu" id="{nom}">{tete}{contenu}</section>')
        sommaire.append(f'<li><a href="#{nom}"><b>{titre}</b></a>{sous_titres}</li>')
    style = (ASSETS / "mise-en-page.css").read_text(encoding="utf-8")
    placement = (ASSETS / "placer-avant-impression.js").read_text(encoding="utf-8")
    # Seul ce script s'exécute : la règle de sécurité du document porte son empreinte.
    empreinte = base64.b64encode(hashlib.sha256(placement.encode()).digest()).decode()
    regle = f"default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-{empreinte}'"
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{regle}">
<title>{escape(infos["titre"])}</title>
<style>{style}{pied(infos, provisoire)}</style>
<script>{placement}</script>
</head>
<body>
{page_de_garde}
{fiche(infos, pivot, credits)}
{notice(pivot, credits)}
<section class="sommaire"><h2 class="section">Sommaire</h2><ul>{"".join(sommaire)}</ul></section>
{"".join(sections)}
</body>
</html>
"""
