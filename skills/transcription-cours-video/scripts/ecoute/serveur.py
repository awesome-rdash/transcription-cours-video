"""Serveur local de la page d'écoute : sur cette machine seulement, jusqu'à « J'ai fini »."""

import json
import mimetypes
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from cours.corrections import a_lever
from cours.dossier import Cours
from ecoute.donnees import donnees
from ecoute.etat import enregistrer, lire_etat
from socle.chemins import SKILL
from socle.console import erreur

DOSSIER = SKILL / "assets" / "ecoute"
# Seuls fichiers servis : la page, son style et ses modules, par leur nom exact.
PAGE = {"/": "ecoute.html"} | {f"/{f.name}": f.name for f in DOSSIER.glob("*") if f.suffix in {".css", ".js"}}
SONS = {".m4a": "audio/mp4", ".mka": "audio/x-matroska", ".opus": "audio/ogg"}  # inconnus de Windows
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


class Page(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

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

    def envoyer_audio(self):
        """Par morceaux, avec Range : sans lui, le navigateur ne peut pas sauter à une minute."""
        fichier = self.server.audio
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
        chemin = unquote(urlsplit(self.path).path)
        c = self.server.cours
        try:
            if nom := PAGE.get(chemin):
                genre = {"html": "text/html", "css": "text/css", "js": "text/javascript"}[nom.rsplit(".")[-1]]
                self.repondre(200, (DOSSIER / nom).read_bytes(), f"{genre}; charset=utf-8")
            elif chemin == "/donnees":
                with self.server.verrou:
                    self.repondre(200, donnees(Cours(c.dossier), self.server.doutes))
            elif chemin == "/audio":
                self.envoyer_audio()
            elif chemin[1:] in {d.get("image") for d in c.diapos} and (c.dossier / chemin[1:]).is_file():
                genre = mimetypes.guess_type(chemin)[0] or "image/png"
                self.repondre(200, (c.dossier / chemin[1:]).read_bytes(), genre)
            else:
                self.repondre(404)
        except ConnectionError:  # le navigateur coupe l'audio dès qu'on saute ailleurs
            self.close_connection = True

    def do_POST(self):
        # Un corps JSON oblige un autre site à demander une permission, qui n'est jamais donnée.
        if not self.locale() or self.headers.get("Content-Type") != "application/json":
            self.close_connection = True
            return self.repondre(403)
        try:
            recu = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            with self.server.verrou:
                reponse = enregistrer(Cours(self.server.cours.dossier), recu)
        except (ValueError, KeyError, TypeError) as e:
            return self.repondre(400, {"erreur": str(e)})
        self.repondre(200, reponse)
        if recu.get("fini"):
            threading.Thread(target=self.server.shutdown).start()


def genre_du_son(fichier):
    return SONS.get(fichier.suffix) or mimetypes.guess_type(fichier.name)[0] or "application/octet-stream"


def audio_du_cours(c):
    if fichier := next(iter(sorted(c.travail.glob("audio.*"))), None):
        return fichier
    erreur("pas d'audio dans travail/ : le récupérer avec 1-recuperer-video.py audio, puis relancer.")


def creer_serveur(c, doutes=False):
    """Sur cette machine seulement, sur un port libre."""
    audio = audio_du_cours(c)
    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Page)
    serveur.daemon_threads = True
    serveur.cours, serveur.audio, serveur.doutes, serveur.verrou = c, audio, doutes, threading.Lock()
    return serveur


def ouvrir(c, navigateur, doutes=False):
    manquants = [f.name for f in c.morceaux("redige.md") if not f.exists()]
    if manquants or not c.lots:
        erreur(f"texte pas encore rédigé : {', '.join(manquants) or 'aucun lot'}.")
    if doutes and not a_lever(c):
        erreur("aucun point à trancher : rien à ouvrir.")
    donnees(c)  # une erreur doit sortir ici, pas dans la page
    serveur = creer_serveur(c, doutes)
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
        f"{len(etat['blocs'])} texte(s) modifié(s), {len(etat['reponses'])} réponse(s). Lancer « reprendre »."
    )
