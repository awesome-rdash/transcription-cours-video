"""Dossiers de cours, registre des cours déjà faits, livraison, nettoyage.

recuperer.py lister <url|dossier> | cours.py lister     tableau ✅ 🟠 🔴
cours.py creer <dossier de travail>        < infos.json crée le dossier du cours
cours.py completer <cours>                 < infos.json ajoute ou corrige des informations
cours.py livrer <cours> <dossier final> [--pdf-seul]    copie le texte rédigé, ses images et le PDF
cours.py nettoyer <cours>                               supprime l'audio et la vidéo
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from commun import MAISON, ecrire_json, erreur, hms, lire_json, slug

REGISTRE = MAISON / "registre.json"
FICHIERS = ["transcription-brute.md", "texte-redige.md", "resume.md", "corrections.md"]
# Repris d'un cours à l'autre depuis reglages.json, pour ne pas les redemander.
REPRIS = ["realise_par", "organisme", "logo", "diplome", "annee_etude", "annee_universitaire", "semestre"]


def identifiant(video):
    """Stable d'une fois à l'autre : identifiant de la plateforme, sinon empreinte."""
    if video.get("id"):
        return video["id"]
    lien = video.get("lien") or ""
    if m := re.search(r"/Panopto/.*?[?&#]id=([0-9a-fA-F-]{36})", lien):
        return "panopto:" + m[1].lower()
    if m := re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|live/|shorts/|embed/))([\w-]{11})", lien):
        return "youtube:" + m[1]
    if video.get("fichier") and Path(video["fichier"]).is_file():
        chemin = Path(video["fichier"])
        with open(chemin, "rb") as f:
            return "fichier:" + hashlib.sha256(f.read(1 << 20) + str(chemin.stat().st_size).encode()).hexdigest()[:16]
    if lien:
        return "lien:" + hashlib.sha256(lien.encode()).hexdigest()[:16]
    raise ValueError(f"ni id, ni lien, ni fichier : {video.get('titre')}")


def statut(ident, registre):
    """Lu sur le disque : fait seulement si tous les fichiers voulus sont encore là."""
    dossier = registre.get(ident, {}).get("dossier")
    infos = lire_json(Path(dossier) / "travail" / "infos.json", {}) if dossier else {}
    voulus = FICHIERS + (["document.pdf"] if infos.get("pdf") else [])
    if dossier and all((Path(dossier) / f).exists() for f in voulus):
        return "✅"
    if dossier and (Path(dossier) / "travail" / "infos.json").exists():
        return "🟠"
    return "🔴"


def lire_entree():
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError as e:
        erreur(f"JSON attendu sur l'entrée standard ({e}).")


def tableau(videos, registre):
    lignes = ["| | N° | Titre | Date | Durée |", "|---|---|---|---|---|"]
    for n, v in enumerate(videos, 1):
        titre = (v.get("titre") or "sans titre").replace("|", "\\|").replace("[", "(").replace("]", ")")
        titre = f"[{titre}]({v['lien']})" if v.get("lien") else titre
        duree = hms(v["duree"]) if v.get("duree") else "?"
        etat = statut(identifiant(v), registre)
        lignes.append(f"| {etat} | {n} | {titre} | {v.get('date') or '?'} | {duree} |")
    total = hms(sum(v.get("duree") or 0 for v in videos))
    lignes += ["", f"{len(videos)} vidéo(s), {total} au total. ✅ fait · 🟠 commencé · 🔴 pas encore fait"]
    return "\n".join(lignes)


def dossier_libre(base):
    """`base`, ou `base-2`, `base-3`... s'il existe déjà."""
    dossier, n = base, 2
    while dossier.exists():
        dossier, n = base.with_name(f"{base.name}-{n}"), n + 1
    return dossier


def creer(racine, infos):
    """Rend (dossier du cours, vrai s'il vient d'être créé)."""
    if not infos.get("titre"):
        erreur("il manque au moins « titre » dans les informations.")
    reglages = lire_json(MAISON / "reglages.json", {})
    infos = {**{k: reglages[k] for k in REPRIS if reglages.get(k)}, **infos}
    infos["id"] = identifiant(infos)
    registre = lire_json(REGISTRE, {})
    if statut(infos["id"], registre) != "🔴":
        return Path(registre[infos["id"]]["dossier"]), False
    infos.setdefault("mode", "rapide")
    infos.setdefault("date_acces", datetime.now().astimezone().isoformat(timespec="minutes"))
    dossier = dossier_libre(Path(racine).expanduser().resolve() / (slug(infos["titre"], 80) or "cours"))
    (dossier / "images").mkdir(parents=True)
    ecrire_json(dossier / "travail" / "infos.json", infos)
    registre[infos["id"]] = {
        "titre": infos["titre"],
        "lien": infos.get("lien"),
        "dossier": str(dossier),
        "date": infos["date_acces"],
    }
    ecrire_json(REGISTRE, registre)
    return dossier, True


def fiche_du_cours(dossier):
    fiche = Path(dossier) / "travail" / "infos.json"
    if not fiche.exists():
        erreur(f"{dossier} n'est pas un dossier de cours.")
    return fiche


def completer(dossier, ajouts):
    fiche = fiche_du_cours(dossier)
    ecrire_json(fiche, {**lire_json(fiche), **ajouts})


def nom_pdf(infos):
    """S3 - UE 2.11 - CM 4 - Titre.pdf ; ce qui n'est pas connu disparaît."""
    semestre = str(infos.get("semestre") or "")
    morceaux = [
        f"S{semestre}" if semestre.isdigit() else semestre,
        f"UE {infos['ue_numero']}" if infos.get("ue_numero") else "",
        f"{infos.get('type') or ''} {infos['numero']}" if infos.get("numero") else "",
        infos["titre"][:120],
    ]
    # Les caractères interdits dans un nom de fichier Windows deviennent des espaces.
    propres = [" ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", m).split()) for m in morceaux]
    return " - ".join(m for m in propres if m) + ".pdf"


def copies_a_faire(dossier, infos, cible, pdf_seul):
    """{fichier du dossier de travail: sa copie}, sans les images."""
    pdf = dossier / "document.pdf"
    if pdf_seul:
        return {pdf: cible}
    copies = {dossier / "texte-redige.md": cible / "texte-redige.md"}
    if infos.get("pdf") or pdf.exists():
        copies[pdf] = cible / nom_pdf(infos)
    return copies


def retirer_anciens_pdf(livres, nouveau):
    """Le titre ou le numéro a changé : la nouvelle copie remplace celle livrée au même endroit sous l'ancien nom."""
    for ancien in map(Path, livres):
        if ancien.suffix != ".pdf" or ancien.parent != nouveau.parent or ancien == nouveau:
            continue
        try:
            ancien.unlink(missing_ok=True)
        except OSError:
            print(f"Copie faite, mais l'ancienne est ouverte ailleurs : {ancien}")
            print("La fermer, puis relancer pour la retirer.")


def livrer(dossier, final, pdf_seul=False):
    """Copie les fichiers finaux ; n'écrase que ce qui a été livré pour ce même cours."""
    dossier, final = Path(dossier).resolve(), Path(final).expanduser().resolve()
    fiche = fiche_du_cours(dossier)
    infos = lire_json(fiche)
    cible = final / (nom_pdf(infos) if pdf_seul else dossier.name)
    copies = copies_a_faire(dossier, infos, cible, pdf_seul)
    if manquants := [f.name for f in copies if not f.exists()]:
        erreur(f"pas encore produit : {', '.join(manquants)}.")
    livres = infos.get("livres", [])
    if cible.exists() and str(cible) not in livres:
        erreur(f"{cible} existe déjà et ne vient pas de ce cours : changer le titre ou le dossier.")

    # Noté avant la copie : une livraison coupée peut être relancée.
    cible_pdf = copies.get(dossier / "document.pdf")
    nouveaux = [str(c) for c in dict.fromkeys([cible, cible_pdf]) if c and str(c) not in livres]
    if nouveaux:
        ecrire_json(fiche, {**infos, "livres": [*livres, *nouveaux]})

    try:
        for source, copie in copies.items():
            copie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copie)
        if not pdf_seul and any((dossier / "images").glob("*")):
            shutil.copytree(dossier / "images", cible / "images", dirs_exist_ok=True)
    except OSError as e:
        erreur(f"copie incomplète, fichier ouvert ou dossier inaccessible ? Relancer ensuite. ({e})")
    if cible_pdf:
        retirer_anciens_pdf(livres, cible_pdf)
    return cible


def nettoyer(dossier):
    """Ne touche qu'aux médias que le skill a lui-même mis dans travail/."""
    travail = Path(dossier) / "travail"
    retires = [f for motif in ("audio.*", "video.*", "video-*.*") for f in travail.glob(motif)]
    for f in retires:
        f.unlink()
    return [f.name for f in retires]


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "creer", "completer", "livrer", "nettoyer"])
    analyseur.add_argument("dossier", nargs="?")
    analyseur.add_argument("final", nargs="?")
    analyseur.add_argument("--pdf-seul", action="store_true")
    args = analyseur.parse_args()

    if args.action != "lister" and not args.dossier:
        erreur("indiquer le dossier.")
    if args.action == "lister":
        print(tableau(lire_entree(), lire_json(REGISTRE, {})))
    elif args.action == "creer":
        dossier, nouveau = creer(args.dossier, lire_entree())
        print(f"{'Créé' if nouveau else 'Déjà commencé ou fait, dossier repris'} : {dossier}")
    elif args.action == "completer":
        completer(args.dossier, lire_entree())
        print("Informations mises à jour.")
    elif args.action == "livrer":
        if not args.final:
            erreur("indiquer le dossier final.")
        print("Livré :", livrer(args.dossier, args.final, args.pdf_seul))
    else:
        print("Supprimés :", ", ".join(nettoyer(args.dossier)) or "rien")


if __name__ == "__main__":
    main()
