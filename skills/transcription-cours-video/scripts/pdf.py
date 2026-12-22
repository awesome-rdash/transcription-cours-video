"""Met en page : page de garde, fiche technique, sommaire, résumé, texte rédigé, corrections.

    pdf.py <cours> [--proteger]

Refuse tant qu'un doute ou un écart n'a pas été tranché (parties.py a-lever).
Imprime avec Chrome, Edge ou Chromium, sans fenêtre. Sans navigateur, laisse document.html à imprimer.
--proteger : l'utilisateur tape un mot de passe dans une fenêtre. Il n'est ni affiché ni enregistré.
"""
import argparse
import base64
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from html import escape
from pathlib import Path

from commun import SKILL, ecrire, erreur, hms, lire_json
from parties import Cours, a_lever, assembler, controler

MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
CSS = """
@page { size: A4; margin: 20mm 18mm 18mm; @bottom-right { content: counter(page) " / " counter(pages); font: 8.5pt "Segoe UI", Arial, sans-serif; color: #6b7785; } }
@page garde { margin: 0; @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font: 10.5pt/1.5 "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: #1d2733; margin: 0; }
a { color: #0f5c7a; text-decoration: none; overflow-wrap: anywhere; }
.garde { page: garde; height: 296.9mm; padding: 24mm 22mm 20mm 32mm; border-left: 10mm solid #0f5c7a; display: flex; flex-direction: column; }
.garde .organisme { font-size: 15pt; font-weight: 600; } .garde .diplome { font-size: 11.5pt; color: #51606f; margin-top: 1.5mm; }
.garde img { max-height: 22mm; max-width: 70mm; margin-bottom: 6mm; display: block; }
.garde .centre { margin: auto 0; } .garde .ue { font-size: 13pt; color: #0f5c7a; font-weight: 600; margin-bottom: 5mm; }
.garde h1 { font-size: 32pt; line-height: 1.15; margin: 0; overflow-wrap: break-word; } .garde .seance { font-size: 14pt; color: #51606f; margin-top: 5mm; }
.garde .bas { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm 10mm; border-top: .4mm solid #c9d3dc; padding-top: 7mm; }
.garde .bas span { display: block; font-size: 9pt; color: #51606f; } .garde .bas b { font-size: 12pt; font-weight: 600; }
section { break-before: page; }
section h2.section { font-size: 20pt; margin: 0 0 6mm; padding: 0; border: 0; color: #0f5c7a; }
.fiche h3 { font-size: 11.5pt; color: #0f5c7a; margin: 5mm 0 1.5mm; break-after: avoid; }
.fiche dl { display: grid; grid-template-columns: 46mm 1fr; gap: 1mm 4mm; margin: 0; font-size: 9.5pt; line-height: 1.4; }
.fiche dt { color: #51606f; } .fiche dd { margin: 0; } .avertissement { font-size: 8.5pt; color: #51606f; margin-top: 3mm; line-height: 1.4; }
.alerte { background: #fdf3dc; border: .3mm solid #e4c36a; border-radius: 1.5mm; padding: 3mm 4mm; font-size: 9.5pt; }
.sommaire ul { list-style: none; padding-left: 0; } .sommaire ul ul { padding-left: 6mm; } .sommaire li { margin: 1mm 0; }
.contenu h2 { font-size: 15pt; margin: 9mm 0 3mm; padding-bottom: 1.5mm; border-bottom: .4mm solid #c9d3dc; break-after: avoid; }
.contenu h3 { font-size: 11.5pt; margin: 6mm 0 2mm; break-after: avoid; } .contenu p { margin: 0 0 2.5mm; }
.contenu p:has(> img) { break-after: avoid; } .contenu img { max-width: 120mm; max-height: 72mm; border: .3mm solid #c9d3dc; display: block; }
.contenu ul, .contenu ol { margin: 0 0 3mm; padding-left: 6mm; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; } th, td { border: .3mm solid #c9d3dc; padding: 1.2mm 2mm; text-align: left; vertical-align: top; overflow-wrap: break-word; }
th { background: #eef3f6; white-space: nowrap; } tr { break-inside: avoid; }
"""


def date_fr(texte):
    """2026-12-22 ou 2026-12-22T23:40+01:00 ; tout autre texte est rendu tel quel."""
    try:
        d = datetime.fromisoformat(texte)
    except (TypeError, ValueError):
        return texte
    jour = f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"
    return jour if len(texte) == 10 else f"{jour} à {d.hour} h {d.minute:02d}"


def lien(url):
    return f'<a href="{escape(url)}">{escape(url)}</a>' if re.match(r"https?://", url or "") else escape(url or "")


def corps(fichier):
    return fichier.read_text(encoding="utf-8").split("\n---\n", 1)[1]


def integrer(chemin):
    """Image dans le HTML : le fichier reste lisible où qu'on le déplace."""
    genre = mimetypes.guess_type(chemin.name)[0] or "image/png"
    return f"data:{genre};base64," + base64.b64encode(chemin.read_bytes()).decode()


def rendre(texte, dossier, prefixe):
    import markdown
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc"], extension_configs={"toc": {"slugify": lambda v, s: f"{prefixe}-" + re.sub(r"\W+", "-", v.lower()), "toc_depth": "2-3"}})
    html = md.convert(re.sub(r"(?m)^(?!\s*[-*|]|\s*\d+\.|\s*$)(.*)\n(?=[-*] )", r"\1\n\n", texte))

    def image(m):
        chemin = dossier / m[1]
        return f'src="{integrer(chemin)}"' if chemin.is_file() else m[0]
    return re.sub(r'src="(images/[^"]+)"', image, html), md.toc


def lignes(titre, paires):
    pleines = [(k, v) for k, v in paires if v]
    if not pleines:
        return ""
    return f"<h3>{titre}</h3><dl>" + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in pleines) + "</dl>"


def garde(i, dossier):
    e = lambda k: escape(str(i.get(k) or ""))
    logo = Path(i["logo"]).expanduser() if i.get("logo") else None
    ue = " · ".join(x for x in [f"UE {e('ue_numero')}" if i.get("ue_numero") else "", e("ue_nom")] if x)
    seance = " ".join(x for x in [e("type"), e("numero")] if x)
    faits = [("Intervenant", e("intervenant")), ("Année universitaire", e("annee_universitaire")), ("Semestre", e("semestre")),
             ("Date de la vidéo", escape(date_fr(i.get("date_video")) or "")), ("Durée", hms(i["duree"]) if i.get("duree") else "")]
    return f"""<div class="garde"><div>
{f'<img src="{integrer(logo)}" alt="">' if logo and logo.is_file() else ''}
<div class="organisme">{e('organisme')}</div>
<div class="diplome">{' · '.join(x for x in [e('diplome'), e('annee_etude')] if x)}</div></div>
<div class="centre">{f'<div class="ue">{ue}</div>' if ue else ''}<h1>{e('titre')}</h1>{f'<div class="seance">{seance}</div>' if seance else ''}</div>
<div class="bas">{''.join(f'<div><span>{k}</span><b>{v}</b></div>' for k, v in faits if v)}</div></div>"""


def fiche(i, t, credits, corrections):
    e = lambda x: escape(str(x)) if x else ""
    compte = lambda type_: sum(c.get("type") == type_ for c in corrections)
    auteurs = i.get("auteurs_support") or []
    auteurs = ", ".join(auteurs) if isinstance(auteurs, list) else auteurs
    manques = i.get("manques") or []
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
<div class="alerte">Texte produit par une IA à partir de l'enregistrement, non relu par l'intervenant.
{compte('correction')} correction(s) de la transcription. {compte('doute') + compte('ecart')} incertitude(s) ou écart(s), tous tranchés par {e(i.get('realise_par')) or 'la personne qui a réalisé ce document'} : voir la fin du document.</div>
{lignes("Source", [("Vidéo récupérée depuis", lien(i.get('lien')) or e(i.get('fichier') and Path(i['fichier']).name)), ("Par", e(i.get('realise_par'))), ("Accès le", e(date_fr(i.get('date_acces')))), ("Ressource associée", e(i.get('ressource'))), ("Parties manquantes", e(' ; '.join(manques) if isinstance(manques, list) else manques))])}
{lignes("Droits", [("Intervenant", e(i.get('intervenant'))), ("Auteurs du support", e(auteurs)), ("Organisme", e(i.get('organisme'))), ("Accord", e(i.get('accord'))), ("Partage", e(i.get('partage') or 'usage personnel, ne pas diffuser'))])}
{lignes("Transcription audio", [("Logiciel", e(t.get('logiciel'))), ("Modèle", e(t.get('modele'))), ("Langue", e(t.get('langue'))), ("Machine", e(t.get('materiel'))), ("Temps de calcul", f"{t['calcul_s'] / 60:.0f} min" if t.get('calcul_s') else ''), ("Faite le", e(date_fr(t.get('date')))), ("Volume", f"{t['mots']} mots" if t.get('mots') else '')])}
{lignes("Rédaction et résumé", [("Modèle d'IA", e(i.get('redaction_modele'))), ("Niveau d'effort", e(i.get('redaction_effort')))])}
{lignes("Outil", [("Nom", e(credits['outil'])), ("Conçu par", e(credits['auteur'])), ("Version", e(credits['version'])), ("Licence", e(credits['licence']) + " (outil seulement, pas le contenu du cours)"), ("Code source", lien(credits['depot'])), ("Ça vous aide ? Faites un don", lien(credits.get('don')))])}
<p class="avertissement">{e(credits['avertissement'])}</p></section>"""


def page_html(dossier):
    dossier = Path(dossier)
    c = Cours(dossier)
    if points := a_lever(c):
        erreur(f"{len(points)} doute(s) ou écart(s) à trancher avant le PDF : voir « parties.py a-lever ».")
    if not controler(c):
        erreur("le contrôle signale des points à corriger : aucun PDF créé.")
    assembler(c)
    infos, corrections = c.infos, c.corrections()
    sections, sommaire = [], []
    for nom, titre in (("resume", "Résumé"), ("texte-redige", "Texte rédigé"), ("corrections", "Corrections et décisions")):
        contenu, toc = rendre(corps(dossier / f"{nom}.md"), dossier, nom)
        sections.append(f'<section class="contenu" id="{nom}"><h2 class="section">{titre}</h2>{contenu}</section>')
        sommaire.append(f'<li><a href="#{nom}"><b>{titre}</b></a>{toc if nom == "texte-redige" else ""}</li>')
    return f"""<!DOCTYPE html><html lang="{escape(infos.get('langue_document') or 'fr')}"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{escape(infos['titre'])}</title><style>{CSS}</style></head><body>
{garde(infos, dossier)}
{fiche(infos, c.transcription, lire_json(SKILL / 'credits.json'), corrections)}
<section class="sommaire"><h2 class="section">Sommaire</h2><ul>{''.join(sommaire)}</ul></section>
{''.join(sections)}</body></html>
"""


def navigateur():
    for nom in ("chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge", "microsoft-edge"):
        if chemin := shutil.which(nom):
            return chemin
    candidats = [Path(os.environ[v]) / s for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA") if os.environ.get(v)
                 for s in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")]
    candidats += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"), Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    return next((str(c) for c in candidats if c.is_file()), None)


def imprimer(html, sortie, programme):
    """Profil jetable : le navigateur ouvert de l'utilisateur n'est pas touché."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profil:
        subprocess.run([programme, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profil}",
                        "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={sortie}", html.as_uri()],
                       capture_output=True, timeout=300)
    return sortie.is_file() and sortie.stat().st_size > 0


def demander_mot_de_passe():
    import tkinter
    from tkinter import messagebox, simpledialog
    racine = tkinter.Tk()
    racine.withdraw()
    racine.attributes("-topmost", True)
    try:
        while True:
            mdp = simpledialog.askstring("PDF protégé", "Mot de passe du PDF :", show="•", parent=racine)
            if not mdp:
                return None
            if mdp == simpledialog.askstring("PDF protégé", "Encore une fois :", show="•", parent=racine):
                return mdp
            messagebox.showerror("PDF protégé", "Les deux mots de passe sont différents.", parent=racine)
    finally:
        racine.destroy()


def chiffrer(source, sortie, mot_de_passe):
    from pypdf import PdfReader, PdfWriter
    pdf = PdfWriter(clone_from=PdfReader(str(source)))
    pdf.encrypt(mot_de_passe, algorithm="AES-256")
    provisoire = sortie.with_name(sortie.name + ".tmp")
    pdf.write(str(provisoire))
    provisoire.replace(sortie)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("dossier")
    a.add_argument("--proteger", action="store_true")
    a = a.parse_args()
    dossier = Path(a.dossier).resolve()
    contenu = page_html(dossier)
    a.proteger = a.proteger or lire_json(dossier / "travail" / "infos.json", {}).get("pdf") == "protégé"
    mdp = demander_mot_de_passe() if a.proteger else None
    if a.proteger and not mdp:
        erreur("pas de mot de passe donné : aucun PDF créé.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html, brut = Path(tmp) / "document.html", Path(tmp) / "document.pdf"
        ecrire(html, contenu)
        programme = navigateur()
        if not programme or not imprimer(html, brut, programme):
            if a.proteger:
                erreur("impression impossible (Chrome, Edge ou Chromium nécessaire) : aucun PDF protégé créé.")
            ecrire(dossier / "document.html", contenu)
            print("Pas de navigateur utilisable : ouvrir document.html et l'imprimer en PDF.")
            sys.exit()
        try:
            if mdp:
                chiffrer(brut, dossier / "document.pdf", mdp)
            else:
                shutil.copyfile(brut, dossier / "document.pdf")
        except PermissionError:
            erreur("document.pdf est ouvert dans un autre programme : le fermer, puis relancer.")
    print(f"document.pdf écrit{', protégé par mot de passe' if mdp else ''} ({(dossier / 'document.pdf').stat().st_size / 1e6:.1f} Mo).")
