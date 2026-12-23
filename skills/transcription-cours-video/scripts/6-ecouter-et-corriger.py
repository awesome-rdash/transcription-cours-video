"""Relecture humaine, dans une page : la personne tranche les doutes, ou écoute tout le cours et corrige le texte.

    6-ecouter-et-corriger.py ouvrir    <cours> [--doutes] [--navigateur]   sert la page jusqu'à « J'ai fini »
    6-ecouter-et-corriger.py reprendre <cours> [--par "Nom"]               reporte ses corrections et ses réponses

--doutes : montre seulement les diapos qui ont un point à trancher.

La page ne sort pas de la machine. Tout est enregistré au fur et à mesure dans travail/ecoute.json :
relancer « ouvrir » reprend où la personne s'était arrêtée.
"""

import argparse
import difflib
import hashlib
import json
import mimetypes
import re
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from urllib.parse import unquote, urlsplit

from commun import SKILL, ecrire, ecrire_json, erreur, fiche_du_cours, hms, lire_json
from cours.corrections import a_lever
from cours.dossier import Cours
from cours.relecture import relecture_humaine
from mise_en_page import rendre
from redaction.marques import DOUTE, MARQUE

FIXES = re.compile(r"(^## .+$|\{\{diapo \d+\}\})", re.M)  # ce que la page montre sans laisser le modifier
PAGE = {"/": "ecoute.html", "/ecoute.css": "ecoute.css", "/ecoute.js": "ecoute.js"}
SONS = {".m4a": "audio/mp4", ".mka": "audio/x-matroska", ".opus": "audio/ogg"}  # inconnus de Windows
SECURITE = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"


# Texte rédigé, découpé en blocs modifiables


def morceaux(lot):
    """Blocs de texte aux rangs pairs, titres et marques de diapo aux rangs impairs."""
    return FIXES.split(lot.with_name(f"{lot.stem}.redige.md").read_text(encoding="utf-8-sig"))


def remplacer(morceau, texte):
    """Garde les lignes vides autour du bloc : seul le texte change."""
    corps, texte = morceau.strip(), texte.strip()
    if corps:
        debut = morceau.index(corps)
        return morceau[:debut] + texte + morceau[debut + len(corps) :]
    return f"\n\n{texte}\n\n" if texte else morceau


def texte_actuel(c, bloc):
    """Texte d'un bloc « 03:4 » (lot, rang) dans le fichier, ou None s'il n'existe plus."""
    nom, rang = bloc.split(":")
    lot = next((f for f in c.lots if f.stem == nom), None)
    parties = morceaux(lot) if lot else []
    return parties[int(rang)].strip() if int(rang) < len(parties) and int(rang) % 2 == 0 else None


# État de l'écoute


def lire_etat(c):
    vide = {"blocs": {}, "ecoutees": [], "reponses": {}, "position": 0, "fini": False}
    return {**vide, **lire_json(c.travail / "ecoute.json", {})}


def numero(point):
    """Repère d'un point à trancher, stable tant que sa ligne ne change pas."""
    return hashlib.sha256(json.dumps(point, sort_keys=True).encode()).hexdigest()[:12]


def enregistrer(c, recu):
    """Une action de la page. Rend ce qu'elle doit afficher, ou lève ValueError si l'action est refusée."""
    etat, reponse = lire_etat(c), {}
    if "bloc" in recu:
        bloc, texte = str(recu["bloc"]), str(recu["texte"]).replace("\r\n", "\n").strip()
        actuel = texte_actuel(c, bloc) if re.fullmatch(r"\d+:\d+", bloc) else None
        if actuel is None:
            raise ValueError("Ce passage n'existe plus : recharge la page.")
        if MARQUE.search(texte) or re.search(r"^#{1,6} ", texte, re.M):
            raise ValueError("Un titre (#) ou une marque de diapo ne peut pas être ajouté ici.")
        avant = etat["blocs"].get(bloc, {}).get("avant", actuel)
        etat["blocs"].pop(bloc, None)
        if texte != avant:
            etat["blocs"][bloc] = {"avant": avant, "texte": texte}
        reponse = {"html": en_html(c, texte), "modifie": texte != avant}
    elif "diapo" in recu:
        diapo = int(recu["diapo"])
        if diapo not in {d["n"] for d in c.diapos}:
            raise ValueError("Diapo inconnue.")
        ecoutees = set(etat["ecoutees"]) - {diapo}
        etat["ecoutees"] = sorted(ecoutees | {diapo} if recu["ecoutee"] else ecoutees)
    elif "point" in recu:
        etat["reponses"].pop(str(recu["point"]), None)
        if texte := str(recu["reponse"]).strip():
            etat["reponses"][str(recu["point"])] = texte
    elif "position" in recu:
        etat["position"] = float(recu["position"])
    elif "fini" in recu:
        etat["fini"] = bool(recu["fini"])
    else:
        raise ValueError("Action inconnue.")
    ecrire_json(c.travail / "ecoute.json", etat)
    return reponse


# Ce que la page affiche


def en_html(c, texte):
    """Même rendu que le PDF. Une marque ⚠ devient un repère cliquable."""
    html = rendre(texte, c.dossier, "ecoute")[0]
    return DOUTE.sub(r'<button type="button" class="a-verifier">⚠ à vérifier, \1</button>', html)


def blocs_par_diapo(c, etat):
    """{diapo: ([titre de partie], [blocs])}, dans l'ordre du texte."""
    rangement = {d["n"]: ([], []) for d in c.diapos}
    diapo, titres = c.diapos[0]["n"], []
    for lot in c.lots:
        sous_diapo = False
        for rang, morceau in enumerate(morceaux(lot)):
            if m := MARQUE.fullmatch(morceau):
                diapo = int(m[1])
                if diapo not in rangement:
                    erreur(f"{lot.stem}.redige.md cite la diapo {diapo}, qui n'existe pas : lancer « controler ».")
                rangement[diapo][0].extend(titres)
                titres, sous_diapo = [], True
            elif rang % 2:
                titres.append(morceau.removeprefix("## "))
                sous_diapo = False
            elif morceau.strip() or sous_diapo:  # une diapo sans texte doit pouvoir en recevoir
                avant = morceau.strip()
                texte = etat["blocs"].get(f"{lot.stem}:{rang}", {}).get("texte", avant)
                bloc = {"id": f"{lot.stem}:{rang}", "avant": avant, "texte": texte, "html": en_html(c, texte)}
                rangement[diapo][1].append(bloc)
    return rangement


def donnees(c, doutes=False):
    etat, points = lire_etat(c), a_lever(c)
    rangement, diapos = blocs_par_diapo(c, etat), []
    for i, (d, segments) in enumerate(c.parties):
        fin = c.diapos[i + 1]["debut"] if i + 1 < len(c.diapos) else float("inf")
        debut = d["debut"] if i else 0
        titres, blocs = rangement[d["n"]]
        diapos.append(
            {
                "n": d["n"],
                "titre": d.get("titre") or "Diapo sans titre",
                "debut": d["debut"],
                "image": d.get("image"),
                "parties": titres,
                "blocs": blocs,
                "ecoutee": d["n"] in etat["ecoutees"],
                "points": [
                    {
                        **{
                            k: x.get(k) or ""
                            for k in ("t", "type", "sujet", "origine", "justification", "recommandation")
                        },
                        "sources": x.get("sources") or [],
                        "id": numero(x),
                        "reponse": etat["reponses"].get(numero(x), ""),
                    }
                    for x in points
                    if debut <= x["t"] < fin
                ],
                "segments": [[s["debut"], s["fin"], s["texte"]] for s in segments],
            }
        )
    return {"titre": c.infos.get("titre"), "doutes": doutes, "position": etat["position"], "diapos": diapos}


# Serveur local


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
                self.repondre(200, (SKILL / "assets" / nom).read_bytes(), f"{genre}; charset=utf-8")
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


# Reprise par Claude


def montrer(avant, apres):
    """Changements mot à mot : [-retiré-] {+ajouté+}."""
    a, b, sortie = avant.split(), apres.split(), []
    for action, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if action == "equal":
            sortie.append(" ".join(a[i:j]))
            continue
        sortie += [f"[-{' '.join(a[i:j])}-]"] if i < j else []
        sortie += [f"{{+{' '.join(b[k:m])}+}}"] if k < m else []
    return " ".join(sortie)


def reporter(c, etat):
    """Écrit les blocs modifiés dans les lots. Rend (reportés, en conflit) ; un conflit n'est jamais écrit."""
    reportes, conflits = [], []
    diapo = c.diapos[0]
    par_n = {d["n"]: d for d in c.diapos}
    for lot in c.lots:
        parties, change = morceaux(lot), False
        for rang, morceau in enumerate(parties):
            if (m := MARQUE.fullmatch(morceau)) and int(m[1]) in par_n:
                diapo = par_n[int(m[1])]
            if not (bloc := etat["blocs"].get(f"{lot.stem}:{rang}")):
                continue
            ligne = {**bloc, "bloc": f"{lot.stem}:{rang}", "diapo": diapo["n"], "t": diapo["debut"]}
            if rang % 2 or morceau.strip() not in (bloc["avant"], bloc["texte"]):  # `texte` : reprise coupée
                conflits.append(ligne)
                continue
            if morceau.strip() == bloc["avant"]:
                parties[rang], change = remplacer(morceau, bloc["texte"]), True
            reportes.append(ligne)
        if change:
            ecrire(lot.with_name(f"{lot.stem}.redige.md"), "".join(parties))
    vus = {x["bloc"] for x in reportes + conflits}
    conflits += [{**b, "bloc": n, "diapo": "?", "t": 0} for n, b in etat["blocs"].items() if n not in vus]
    return reportes, conflits


def noter_reponses(c, etat):
    """Les réponses deviennent les décisions de l'étape 6. Rend les points notés."""
    ouverts = a_lever(c)
    decisions = {str(i): etat["reponses"][numero(x)] for i, x in enumerate(ouverts, 1) if numero(x) in etat["reponses"]}
    if decisions:
        import_module("6-trancher-doutes").lever(c, decisions)
    return [(ouverts[int(i) - 1], decision) for i, decision in decisions.items()]


def reprendre(c, par):
    if not (c.travail / "ecoute.json").exists():
        erreur("aucune écoute commencée pour ce cours.")
    etat = lire_etat(c)
    reportes, conflits = reporter(c, etat)
    notes = noter_reponses(c, etat)
    etat["blocs"] = {x["bloc"]: {"avant": x["avant"], "texte": x["texte"]} for x in conflits}
    etat["reponses"] = {}
    etat["reportes"] = [*etat.get("reportes", []), *reportes]
    ecrire_json(c.travail / "ecoute.json", etat)

    fiche, par = fiche_du_cours(c.dossier), par or c.infos.get("realise_par")
    relecture = {
        "par": par,
        "date": datetime.now().astimezone().date().isoformat(),
        "ecoutees": len(etat["ecoutees"]),
        "total": len(c.diapos),
        "unite": "diapo" if any(d.get("image") for d in c.diapos) else "partie",
    }
    c.infos["relecture_humaine"] = relecture if etat["ecoutees"] else None
    ecrire_json(fiche, c.infos)

    for titre, liste in (("TEXTES MODIFIÉS", reportes), ("CONFLITS, PAS REPORTÉS", conflits)):
        print(f"{titre} : {len(liste)}")
        for x in liste:
            print(f"\n[{hms(x['t'])}] diapo {x['diapo']}, bloc {x['bloc']}")
            print(montrer(x["avant"], x["texte"]))
        print()
    print(f"RÉPONSES NOTÉES : {len(notes)}")
    for x, decision in notes:
        print(f"[{hms(x['t'])}] entendu « {x['origine']} » : {decision}")
    print(f"\nPoints encore à trancher : {len(a_lever(c))}")
    print(f"Mention dans les fichiers : {relecture_humaine(c.infos)}.")
    if etat["ecoutees"] and not par:
        print("Nom inconnu : le demander, puis relancer avec --par.")
    if conflits:
        print("Conflit : le texte a changé pendant l'écoute. Reporter à la main, avec son accord,")
        print("puis retirer ce bloc de « blocs » dans travail/ecoute.json : il bloque le PDF et la livraison.")


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["ouvrir", "reprendre"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--doutes", action="store_true", help="seulement les points à trancher")
    analyseur.add_argument("--navigateur", action="store_true", help="ouvrir dans le navigateur habituel")
    analyseur.add_argument("--par", help="nom de la personne qui a écouté")
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "ouvrir":
        ouvrir(c, args.navigateur, args.doutes)
    else:
        reprendre(c, args.par)


if __name__ == "__main__":
    main()
