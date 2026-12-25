"""Serveur local de la page d'écoute : sur cette machine seulement, jusqu'à « J'ai fini »."""

import json
import mimetypes
import os
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote, urlsplit

from dossier_du_cours.fiche_du_cours import prevoir_ecoute
from phase2c.ecoute.donnees_page_ecoute import donnees
from phase2c.ecoute.etat_ecoute_json import enregistrer, lire_etat
from socle.chemins_du_skill import SKILL
from socle.console_du_script import erreur
from sources_du_cours.trouver_audio import audio_du_cours
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.corrections_jsonl import a_lever

# Seuls fichiers servis, lus au démarrage : une mise à jour ne change pas la moitié d'une page déjà lancée.
FICHIERS = {f.name: f.read_bytes() for f in (SKILL / "assets" / "2c-ecoute").iterdir()}
PAGE = {"/": "page-ecoute.html"} | {f"/{nom}": nom for nom in FICHIERS if nom.endswith((".css", ".js"))}
SONS = {".m4a": "audio/mp4", ".mka": "audio/x-matroska", ".opus": "audio/ogg"}  # inconnus de Windows
GENRES = {"html": "text/html", "css": "text/css", "js": "text/javascript"}
SECURITE = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"


def plage(entete, taille):
    """(début, fin exclue) d'un en-tête Range, None s'il n'y en a pas, ValueError s'il est hors du fichier."""
    m = re.fullmatch(r"bytes=(\d*)-(\d*)", entete or "")
    if not m or not (m[1] or m[2]):
        return None
    debut = int(m[1]) if m[1] else max(taille - int(m[2]), 0)
    fin = min(int(m[2]) + 1, taille) if m[1] and m[2] else taille
    if debut >= fin:
        raise ValueError
    return debut, fin


class Ouverte(NamedTuple):
    """L'écoute d'un cours, telle que la page la demande."""

    cours: Cours
    audio: Path
    doutes: bool


class Page(BaseHTTPRequestHandler):
    """La page d'un seul cours, à la racine. page_accueil_ecoutes.py la reprend pour en servir plusieurs."""

    protocol_version = "HTTP/1.1"

    def viser(self, chemin):
        """(écoute visée, chemin dans sa page)."""
        return self.server.ouverte, chemin

    def terminer(self):
        """« J'ai fini » arrête le serveur."""
        threading.Thread(target=self.server.shutdown).start()

    def log_message(self, *_):
        pass

    def locale(self):
        """Refuse un autre site ouvert dans le navigateur, qui viserait cette adresse."""
        hotes = {f"{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}
        origine = self.headers.get("Origin")
        return self.headers.get("Host") in hotes and (not origine or origine.removeprefix("http://") in hotes)

    def repondre(self, code, contenu=b"", genre="application/json", **entetes):
        if not isinstance(contenu, bytes):
            contenu = json.dumps(contenu, ensure_ascii=False).encode()
        self.send_response(code)
        fixes = {"Content-Type": genre, "Content-Length": len(contenu), "Cache-Control": "no-store"}
        for nom, valeur in {**fixes, "Content-Security-Policy": SECURITE, **entetes}.items():
            self.send_header(nom, str(valeur))
        self.end_headers()
        self.wfile.write(contenu)

    def envoyer_page(self, nom):
        self.repondre(200, FICHIERS[nom], f"{GENRES[nom.rsplit('.')[-1]]}; charset=utf-8")

    def envoyer_audio(self, fichier):
        """Par morceaux, avec Range : sans lui, le navigateur ne peut pas sauter à une minute."""
        taille = fichier.stat().st_size
        try:
            demande = plage(self.headers.get("Range"), taille)
        except ValueError:
            return self.repondre(416, **{"Content-Range": f"bytes */{taille}"})
        debut, fin = demande or (0, taille)
        self.send_response(206 if demande else 200)
        self.send_header("Content-Type", genre_du_son(fichier))
        self.send_header("Content-Length", str(fin - debut))
        self.send_header("Accept-Ranges", "bytes")
        if demande:
            self.send_header("Content-Range", f"bytes {debut}-{fin - 1}/{taille}")
        self.end_headers()
        with open(fichier, "rb") as f:
            f.seek(debut)
            reste = fin - debut
            while reste and (lu := f.read(min(reste, 1 << 18))):
                self.wfile.write(lu)
                reste -= len(lu)

    def do_GET(self):
        if not self.locale():
            return self.repondre(403)
        try:
            self.servir(*self.viser(unquote(urlsplit(self.path).path)))
        except ConnectionError:  # le navigateur coupe l'audio dès qu'on saute ailleurs
            self.close_connection = True
        except SystemExit as e:  # erreur() d'un module : elle ne doit pas se perdre dans ce fil
            self.repondre(500, {"erreur": str(e)})

    def servir(self, ouverte, chemin):
        c = ouverte.cours
        if nom := PAGE.get(chemin):
            self.envoyer_page(nom)
        elif chemin == "/donnees":
            with self.server.verrou:
                self.repondre(200, donnees(Cours(c.dossier), ouverte.doutes))
        elif chemin == "/audio":
            self.envoyer_audio(ouverte.audio)
        elif chemin[1:] in {d.get("image") for d in c.diapos} and (c.dossier / chemin[1:]).is_file():
            genre = mimetypes.guess_type(chemin)[0] or "image/png"
            self.repondre(200, (c.dossier / chemin[1:]).read_bytes(), genre)
        else:
            self.repondre(404)

    def do_POST(self):
        # Un corps JSON oblige un autre site à demander une permission, qui n'est jamais donnée.
        if not self.locale() or self.headers.get("Content-Type") != "application/json":
            self.close_connection = True
            return self.repondre(403)
        try:
            recu = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            ouverte, _ = self.viser(unquote(urlsplit(self.path).path))
            if not ouverte:
                raise ValueError("Cours inconnu.")
            with self.server.verrou:
                reponse = enregistrer(Cours(ouverte.cours.dossier), recu)
        except (ValueError, KeyError, TypeError) as e:
            return self.repondre(400, {"erreur": str(e)})
        self.repondre(200, reponse)
        if recu.get("fini"):
            self.terminer()


class Serveur(ThreadingHTTPServer):
    """Sur cette machine seulement."""

    daemon_threads = True
    # Sous Windows, cette option laisserait deux programmes prendre le même port sans erreur.
    allow_reuse_address = os.name != "nt"

    def __init__(self, port, page):
        super().__init__(("127.0.0.1", port), page)
        self.verrou = threading.Lock()


def genre_du_son(fichier):
    return SONS.get(fichier.suffix) or mimetypes.guess_type(fichier.name)[0] or "application/octet-stream"


def creer_serveur(c, doutes=False):
    """La page d'un seul cours, sur un port libre."""
    ouverte = Ouverte(c, audio_du_cours(c.dossier), doutes)
    serveur = Serveur(0, Page)
    serveur.ouverte = ouverte
    return serveur


def ouvrir(c, navigateur, doutes=False):
    manquants = [f.name for f in c.morceaux("redige.md") if not f.exists()]
    if manquants or not c.lots:
        erreur(f"texte pas encore rédigé : {', '.join(manquants) or 'aucun lot'}.")
    if doutes and not a_lever(c):
        erreur("aucun point à trancher : rien à ouvrir.")
    donnees(c)  # une erreur doit sortir ici, pas dans la page
    serveur = creer_serveur(c, doutes)
    if not doutes and prevoir_ecoute(c.dossier):
        print("Ce cours passe au niveau 2 : provisoire tant qu'il n'est pas écouté en entier.")
    enregistrer(c, {"fini": False})
    adresse = f"http://127.0.0.1:{serveur.server_port}/"
    print(f"Page d'écoute : {adresse}", flush=True)
    if navigateur:
        webbrowser.open(adresse)
    serveur.serve_forever()
    serveur.server_close()
    etat = lire_etat(c)
    print(
        f"Page fermée : {len(etat['ecoutees'])} diapo(s) écoutée(s) sur {len(c.diapos)}, "
        f"{len(etat['blocs'])} texte(s) modifié(s), {len(etat['notes'])} note(s), "
        f"{len(etat['reponses'])} réponse(s). Lancer « reprendre »."
    )
