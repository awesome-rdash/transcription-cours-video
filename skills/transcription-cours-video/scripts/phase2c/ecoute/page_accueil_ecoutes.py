"""Page d'accueil des écoutes : tous les cours prêts, à une adresse fixe, sans que Claude soit ouvert."""

import urllib.request
import webbrowser

from phase2c.ecoute.avancement_des_ecoutes import dossiers, pret, tous_les_cours
from phase2c.ecoute.serveur_page_ecoute import PAGE, Ouverte, Page, Serveur
from socle.console_du_script import erreur
from sources_du_cours.trouver_audio import audio_du_cours
from texte_de_travail.contenu_du_cours import Cours

# Fixe : l'adresse peut se garder en favori, et une page restée ouverte se raccroche quand on relance.
PORT = 47811


class Accueil(Page):
    """/ : la liste. /cours/<id>/ : la page d'un cours. /points/<id>/ : ses seuls points à trancher."""

    def viser(self, chemin):
        _, genre, ident, reste = [*chemin.split("/", 3), "", "", ""][:4]
        if genre not in ("cours", "points") or chemin.count("/") < 3:
            return None, chemin
        ouvertes, cle = self.server.ouvertes, (genre, ident)
        if not reste or cle not in ouvertes:  # la page se charge : relire le cours, Claude a pu le changer
            dossier = dossiers().get(ident)
            if not dossier or not pret(dossier):
                return None, chemin
            c = Cours(dossier)
            ouvertes[cle] = Ouverte(c, audio_du_cours(c.dossier), genre == "points")
        return ouvertes[cle], f"/{reste}"

    def servir(self, ouverte, chemin):
        if ouverte:
            super().servir(ouverte, chemin)
        elif chemin == "/liste":
            self.repondre(200, tous_les_cours())
        elif nom := {**PAGE, "/": "page-accueil.html"}.get(chemin):
            self.envoyer_page(nom)
        else:
            self.repondre(404)

    def terminer(self):
        """« J'ai fini » ne ferme que ce cours : la liste reste ouverte."""


def creer_accueil(port=PORT):
    serveur = Serveur(port, Accueil)
    serveur.ouvertes = {}
    return serveur


def deja_lance(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/lister-cours-a-ecouter.js", timeout=5) as r:
            return b"Accueil des" in r.read()
    except OSError:
        return False


def accueillir(navigateur, port=PORT):
    adresse = f"http://127.0.0.1:{port}/"
    try:
        serveur = creer_accueil(port)
    except OSError:
        if not deja_lance(port):
            erreur(f"le port {port} est pris par un autre programme : le fermer, puis relancer.")
        print(f"Page d'accueil des écoutes, déjà lancée : {adresse}")
        if navigateur:
            webbrowser.open(adresse)
        return
    print(f"Page d'accueil des écoutes : {adresse}\nPour l'arrêter : fermer cette fenêtre.", flush=True)
    if navigateur:
        webbrowser.open(adresse)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("Page fermée.")
    finally:
        serveur.server_close()
