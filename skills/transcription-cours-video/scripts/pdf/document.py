"""Le document HTML complet : contrôle, assemble, puis met en page."""

import base64
import hashlib
from html import escape

from cours.corrections import a_lever
from cours.dossier import Cours
from cours.verrous import refuser_ecoute_en_attente, refuser_sans_relecture
from pdf.contenu import corps, rendre
from pdf.fiche import fiche
from pdf.garde import garde
from pdf.notice import notice
from pdf.pied import pied
from pdf.sections import SECTIONS
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler
from socle.chemins import SKILL
from socle.console import erreur
from socle.fichiers import lire_json

ASSETS = SKILL / "assets" / "pdf"


def composer(cours):
    """Document complet, en un seul fichier : images, style et icônes sont dedans."""
    infos = cours.infos
    sections, sommaire = [], []
    for nom, titre in SECTIONS.items():
        contenu, plan = rendre(corps(cours.dossier / f"{nom}.md"), cours.dossier, nom)
        sections.append(f'<section class="contenu" id="{nom}"><h2 class="section">{titre}</h2>{contenu}</section>')
        sous_titres = plan if nom == "texte-redige" else ""
        sommaire.append(f'<li><a href="#{nom}"><b>{titre}</b></a>{sous_titres}</li>')
    sommaire.append('<li><a href="#notice"><b>Notice</b></a></li>')
    credits = lire_json(SKILL / "credits.json")
    style = (ASSETS / "document.css").read_text(encoding="utf-8")
    placement = (ASSETS / "placement.js").read_text(encoding="utf-8")
    empreinte = base64.b64encode(hashlib.sha256(placement.encode()).digest()).decode()
    regle = f"default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-{empreinte}'"
    return f"""<!DOCTYPE html>
<html lang="{escape(infos.get("langue_document") or "fr")}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{regle}">
<title>{escape(infos["titre"])}</title>
<style>{style}{pied(infos)}</style>
<script>{placement}</script>
</head>
<body>
{garde(infos)}
{fiche(infos, cours.transcription, credits, cours.corrections())}
<section class="sommaire"><h2 class="section">Sommaire</h2><ul>{"".join(sommaire)}</ul></section>
{"".join(sections)}
{notice(cours, credits)}
</body>
</html>
"""


def page_html(dossier):
    """Contrôle, assemble, puis met en page."""
    cours = Cours(dossier)
    refuser_ecoute_en_attente(cours.travail)
    if points := a_lever(cours):
        erreur(f"{len(points)} doute(s) ou écart(s) à trancher avant le PDF : voir « 6-trancher-doutes.py lister ».")
    refuser_sans_relecture(cours.infos)
    if not controler(cours):
        erreur("le contrôle signale des points à corriger : aucun PDF créé.")
    assembler(cours)
    return composer(cours)
