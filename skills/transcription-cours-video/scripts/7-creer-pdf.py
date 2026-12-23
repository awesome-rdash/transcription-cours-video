"""Fait document.pdf à partir des fichiers assemblés à l'étape 5.

    7-creer-pdf.py <cours> [--proteger]

Refuse tant qu'un doute ou un écart n'a pas été tranché (6-trancher-doutes.py lister), ou que ce que la personne a
écrit dans la page n'est pas reporté (6-ecouter-et-corriger.py reprendre), ou que la relecture complète n'est pas notée.
Imprime avec Chrome, Edge ou Chromium, sans fenêtre. Sans navigateur, laisse document.html à imprimer.
--proteger : l'utilisateur tape un mot de passe dans une fenêtre. Il n'est ni affiché ni enregistré.
"""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote

from commun import ecrire, erreur, lire_json, refuser_ecoute_en_attente, refuser_sans_relecture
from cours.corrections import a_lever
from cours.dossier import Cours
from mise_en_page import composer
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler

COMMANDES = [
    "chrome",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "msedge",
    "microsoft-edge",
]
DOSSIERS_WINDOWS = ["PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"]
PROGRAMMES_WINDOWS = [r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"]
PROGRAMMES_MAC = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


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


def navigateur():
    for commande in COMMANDES:
        if chemin := shutil.which(commande):
            return chemin
    dossiers = [Path(os.environ[v]) for v in DOSSIERS_WINDOWS if os.environ.get(v)]
    candidats = [d / p for d in dossiers for p in PROGRAMMES_WINDOWS] + [Path(p) for p in PROGRAMMES_MAC]
    return next((str(c) for c in candidats if c.is_file()), None)


def imprimer(html, sortie, programme):
    """Profil jetable : le navigateur ouvert de l'utilisateur n'est pas touché."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profil:
        commande = [
            programme,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            f"--user-data-dir={profil}",
            "--no-pdf-header-footer",
            "--generate-pdf-document-outline",
            f"--print-to-pdf={sortie}",
            html.as_uri(),
        ]
        subprocess.run(commande, capture_output=True, timeout=300)
    return sortie.is_file() and sortie.stat().st_size > 0


def pages_des_ancres(fichier):
    """{ancre: numéro de page} : le navigateur garde dans le PDF les ancres visées par un lien."""
    from pypdf import PdfReader

    pdf = PdfReader(str(fichier))
    return {
        unquote(nom.lstrip("/")): pdf.get_destination_page_number(cible) + 1
        for nom, cible in pdf.named_destinations.items()
    }


def paginer(contenu, pages):
    """Écrit le numéro de page dans chaque lien du sommaire."""

    def lien(m):
        page = pages.get(unquote(m[1]))
        return f'<a href="#{m[1]}">{m[2]}<span class="page">{page}</span></a>' if page else m[0]

    def sommaire(m):
        return re.sub(r'<a href="#([^"]+)">(.*?)</a>', lien, m[0])

    return re.sub(r'<section class="sommaire">.*?</section>', sommaire, contenu, count=1, flags=re.S)


def demander_mot_de_passe():
    """Tapé deux fois dans une fenêtre ; None si la personne annule."""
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


def produire(contenu, sortie, mot_de_passe):
    """Imprime et range le PDF. Faux si aucun navigateur n'y arrive."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html, brut = Path(tmp) / "document.html", Path(tmp) / "document.pdf"
        ecrire(html, contenu)
        programme = navigateur()
        if not programme or not imprimer(html, brut, programme):
            return False
        # Le navigateur ne sait pas écrire un numéro de page dans le sommaire : on le lit, puis on réimprime.
        ecrire(html, paginer(contenu, pages_des_ancres(brut)))
        brut.unlink()
        if not imprimer(html, brut, programme):
            return False
        try:
            if mot_de_passe:
                chiffrer(brut, sortie, mot_de_passe)
            else:
                shutil.copyfile(brut, sortie)
        except PermissionError:
            erreur(f"{sortie.name} est ouvert dans un autre programme : le fermer, puis relancer.")
    return True


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--proteger", action="store_true")
    args = analyseur.parse_args()

    dossier = Path(args.dossier).resolve()
    contenu = page_html(dossier)
    proteger = args.proteger or lire_json(dossier / "travail" / "infos.json", {}).get("pdf") == "protégé"
    mot_de_passe = demander_mot_de_passe() if proteger else None
    if proteger and not mot_de_passe:
        erreur("pas de mot de passe donné : aucun PDF créé.")

    sortie = dossier / "document.pdf"
    if produire(contenu, sortie, mot_de_passe):
        mention = ", protégé par mot de passe" if mot_de_passe else ""
        print(f"document.pdf écrit{mention} ({sortie.stat().st_size / 1e6:.1f} Mo).")
    elif proteger:
        erreur("impression impossible (Chrome, Edge ou Chromium nécessaire) : aucun PDF protégé créé.")
    else:
        ecrire(dossier / "document.html", contenu)
        print("Pas de navigateur utilisable : ouvrir document.html et l'imprimer en PDF.")


if __name__ == "__main__":
    main()
