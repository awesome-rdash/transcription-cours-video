"""L'impression du HTML en PDF par un navigateur sans fenêtre, avec les numéros de page du sommaire."""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote

from phase3.pdf.proteger_par_mot_de_passe import chiffrer
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import copier, ecrire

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
                copier(brut, sortie)
        except PermissionError:
            erreur(f"{sortie.name} est ouvert dans un autre programme : le fermer, puis relancer.")
    return True
