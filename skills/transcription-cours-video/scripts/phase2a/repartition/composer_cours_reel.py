"""Composer un cours réel à partir d'extraits de vidéos déjà transcrites."""

import hashlib
import json
import shutil
from pathlib import Path

from dossier_du_cours.avancement_du_cours import redaction_commencee
from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.creer_cours import creer
from dossier_du_cours.exports_voulus import reponses_a_reprendre
from dossier_du_cours.fiche_du_cours import completer, lire_fiche
from phase2a.repartition.recaler_extraits import parties_sans_diapo, recaler_diapos, recaler_segments
from phase2a.repartition.reunir_audio_extraits import reunir
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json
from socle.horodatages_affiches import en_secondes, hms
from socle.nom_de_fichier_sur import slug
from sources_du_cours.nom_image_diapo import nom_image
from sources_du_cours.planches_de_controle import planches
from sources_du_cours.trouver_audio import audio_du_cours
from texte_de_travail.contenu_du_cours import Cours

# À part : une vidéo du même titre a déjà son dossier à côté.
SOUS_DOSSIER = "cours-recomposes"
# Repris de la première vidéo. Titre, numéro, intervenant et support, non : ils peuvent être ceux d'un autre cours.
REPRIS = (
    "realise_par organisme logo diplome annee_etude annee_universitaire semestre ue_numero ue_nom type date_video "
    "date_acces modele niveau perimetre profil"
).split()


def reunis(valeurs):
    """Les vidéos peuvent différer : chaque valeur une fois."""
    return " ; ".join(dict.fromkeys(str(v) for v in valeurs if v))


def lire_extrait(demande):
    """Rend (vidéo, début, fin) en secondes, ou s'arrête sur ce qui ne va pas."""
    c = Cours(demande["cours"])
    nom = f"« {c.infos.get('titre')} »"
    if c.infos.get("extraits"):
        erreur(f"{nom} est déjà un cours recomposé : partir des vidéos d'origine.")
    if c.transcription.get("etat") != "fini":
        erreur(f"{nom} n'est pas transcrite jusqu'au bout : relancer sa transcription.")
    duree = c.transcription.get("duree_audio") or c.segments[-1]["fin"]
    debut, fin = (
        en_secondes(x) if isinstance(x, str) and x else x or None for x in (demande.get("debut"), demande.get("fin"))
    )
    debut = debut or 0
    if not 0 <= debut < (duree if fin is None else fin) or (fin or 0) > duree + 1:
        limites = f"{hms(debut)} à {hms(fin) if fin is not None else 'la fin'}"
        erreur(f"extrait impossible dans {nom}, qui dure {hms(duree)} : de {limites}.")
    return c, debut, fin


def identifiant(racine, infos):
    """Le même à chaque relance : une coupure se corrige dans le même dossier."""
    cle = [str(Path(racine).expanduser().resolve()), *(str(infos.get(k) or "") for k in ("semestre", "ue_numero"))]
    return "cours:" + hashlib.sha256("|".join([*cle, slug(infos["titre"], 80)]).encode()).hexdigest()[:16]


def informations(racine, donnees, videos):
    premiere = videos[0].infos
    infos = {k: premiere[k] for k in REPRIS if premiere.get(k) is not None}
    infos |= {k: v for k in ("accord", "partage") if (v := reunis(c.infos.get(k) for c in videos))}
    if exports := reponses_a_reprendre(videos[0].dossier):
        infos["exports"] = exports
    infos |= donnees
    return {**infos, "id": identifiant(racine, infos)}


def vider(dossier):
    """Une relance repart de zéro, sauf si la rédaction a commencé : ses numéros de diapo ne vaudraient plus rien."""
    if redaction_commencee(dossier):
        erreur(f"la rédaction de ce cours a commencé, la répartition ne change plus : {dossier}")
    # Écrite en dernier : sans elle, le cours ne peut pas être rédigé.
    chemins = chemins_du_cours(dossier)
    chemins.transcription.unlink(missing_ok=True)
    for image in chemins.images.glob("*.png"):
        image.unlink()


def enregistrer_diapos(dossier, diapos):
    """`diapos` : [(dossier d'origine, diapo recalée)]. Copie les images sous leur nouveau numéro."""
    faites = []
    for n, (origine, d) in enumerate(diapos, 1):
        d = {"n": n, **d}
        if d["image"]:
            source, d["image"] = origine / d["image"], "images/" + nom_image(d)
            shutil.copyfile(source, dossier / d["image"])
        faites.append(d)
    ecrire_json(chemins_du_cours(dossier).diapos, faites)
    planches(dossier, faites)


def transcription_reunie(videos, segments, duree):
    uniques = list({c.dossier: c.transcription for c in videos}.values())
    memes = {
        k: v
        for k in ("version_outil", "logiciel", "modele", "langue", "materiel")
        if (v := reunis(t.get(k) for t in uniques))
    }
    return {
        "etat": "fini",
        **memes,
        "date": max((t.get("date") or "" for t in uniques)),
        "duree_audio": round(duree),
        "calcul_s": sum(t.get("calcul_s") or 0 for t in uniques),
        "mots": sum(len(s["texte"].split()) for s in segments),
    }


def noter_dans_les_videos(ident, anciens, nouveaux):
    """Chaque vidéo sait dans quels cours elle est répartie."""
    for dossier in {*anciens, *nouveaux}:
        fiche = chemins_du_cours(dossier).fiche
        if infos := lire_json(fiche):
            autres = [i for i in infos.get("repartie_dans") or [] if i != ident]
            ecrire_json(fiche, {**infos, "repartie_dans": autres + [ident] * (dossier in nouveaux)})


def composer(racine, demande):
    """Rend (dossier du cours, extraits enregistrés)."""
    if not demande.get("titre") or not demande.get("extraits"):
        erreur("il faut un « titre » et des « extraits ».")
    lus = [lire_extrait(e) for e in demande["extraits"]]
    videos = [c for c, _, _ in lus]
    infos = informations(racine, {k: v for k, v in demande.items() if k != "extraits"}, videos)
    sons = [(audio_du_cours(c.dossier), debut, fin) for c, debut, fin in lus]
    dossier, _ = creer(Path(racine) / SOUS_DOSSIER, infos)
    vider(dossier)
    chemins = chemins_du_cours(dossier)
    anciens = [e["dossier"] for e in lire_fiche(dossier).get("extraits") or []]

    durees = reunir(sons, chemins.sources / "audio.m4a")
    avec_diapos = any(c.chemins.diapos.exists() for c in videos)
    segments, diapos, extraits, place = [], [], [], 0
    for (c, debut, _), duree in zip(lus, durees):
        fin = debut + duree
        gardes = recaler_segments(c.segments, debut, fin, place)
        if c.chemins.diapos.exists():
            recalees = recaler_diapos(c.diapos, c.segments, debut, fin, place)
        else:
            recalees = parties_sans_diapo(gardes, place)
        segments += gardes
        diapos += [(c.dossier, d) for d in recalees]
        origine = {k: c.infos[k] for k in ("id", "titre", "lien", "date_video") if c.infos.get(k)}
        extraits.append({**origine, "dossier": str(c.dossier.resolve()), "debut": debut, "fin": round(fin, 2)})
        place += duree

    ecrire(chemins.segments, "".join(json.dumps(s, ensure_ascii=False) + "\n" for s in segments))
    if avec_diapos:
        enregistrer_diapos(dossier, diapos)
    completer(dossier, {**infos, "extraits": extraits, "duree": round(place), "contenu_verifie": True})
    noter_dans_les_videos(infos["id"], anciens, [e["dossier"] for e in extraits])
    ecrire_json(chemins.transcription, transcription_reunie(videos, segments, place))
    return dossier, extraits


def montrer_coupures(extraits):
    """Les phrases de part et d'autre de chaque coupure, pour voir si elle tombe au bon endroit."""
    for n, e in enumerate(extraits, 1):
        segments = Cours(e["dossier"]).segments
        print(f"\n{n}. « {e['titre']} », de {hms(e['debut'])} à {hms(e['fin'])}")
        for nom, t in (("début", e["debut"]), ("fin", e["fin"])):
            avant = [s for s in segments if (s["debut"] + s["fin"]) / 2 < t][-1:]
            apres = [s for s in segments if (s["debut"] + s["fin"]) / 2 >= t][:1]
            for cote, trouves in (("avant", avant), ("après", apres)):
                texte = trouves[0]["texte"] if trouves else "(rien)"
                sort = "gardé" if (nom == "début") == (cote == "après") else "laissé"
                print(f"   {nom}, {cote} la coupure ({sort}) : {texte}")
