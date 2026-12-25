"""Un cours d'essai à l'ancien rangement, avec tout ce que les vrais ont montré : pour les tests de la migration."""

import json
import os
from pathlib import Path

import banc  # noqa: F401  (ouvre le chemin des scripts)
from dossier_du_cours.journal_de_migration import inventaire


def ecrire(chemin, texte):
    """Sans passer par le socle : les tests de coupure font des centaines de ces cours."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(texte, encoding="utf-8", newline="\n")


def ecrire_json(chemin, donnees):
    ecrire(chemin, json.dumps(donnees, ensure_ascii=False))


DIAPOS = [
    {
        "n": n,
        "debut": 25 * (n - 1),
        "titre": titre,
        "image": f"images/{n}.png",
        "support": {
            "fichier": "Été.pdf",
            "page": n,
            "pris": "page",
            "capture": f"travail/captures/{n}.png",
            "image": f"travail/pages/{n}.png",
        },
    }
    for n, titre in ((1, "Dose"), (2, "Suite"))
]
REDIGE = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}\n\n🗣 Suite.\n"
TEXTE = (
    "# Texte rédigé\n\n- Essai\n\n---\n\n🗣 : à l'oral seulement.\n\n## Traitement\n\n### 1. Dose (00:00)\n\n"
    "![Dose](images/1.png)\n\nOn donne 5 mg, 2 fois.\n\n### 2. Suite (00:25)\n\n![Suite](images/2.png)\n\n🗣 Suite.\n"
)
SEGMENTS = [
    {"debut": 0, "fin": 9, "texte": "On donne 5 mg deux fois."},
    {"debut": 30, "fin": 39, "texte": "Attention à la suite."},
]


def ancien_cours(parent, nom="cours", **infos):
    """Rend son dossier. Le support et un document sont à côté, comme dans les vrais."""
    parent = Path(parent)
    d, t = parent / nom, parent / nom / "travail"
    fiche = {
        "titre": "Essai",
        "id": "essai:1",
        "intervenant": "Dr Anne Martin",
        "relecture_modele": "Opus",
        "contenu_verifie": True,
        "pdf": True,
        "livres": ["L"],
        "ecoute_humaine": True,
        "sources_externes": True,
        "champ_inconnu": {"a": [1]},
    }
    ecrire_json(t / "infos.json", {**fiche, **infos})
    ecrire_json(t / "diapos.json", DIAPOS)
    ecrire_json(t / "horodatages.json", {"videos": [{"fichier": "video-1.mkv", "segments": []}], "diapos": []})
    ecrire_json(t / "transcription.json", {"etat": "fini", "modele": "faux"})
    ecrire(t / "segments.jsonl", "".join(json.dumps(s) + "\n" for s in SEGMENTS))
    ecrire(t / "ressource.md", "## Été.pdf, page 1\n\nx\n\n## consignes.txt, page 1\n\ny\n")
    ecrire(t / "lots" / "01.md", "# Lot 1\n")
    ecrire(t / "lots" / "01.redige.md", REDIGE)
    ecrire(t / "lots" / "01.resume.md", "- 5 mg\n")
    ecrire(t / "lots" / "01.corrections.jsonl", "")
    ecrire(d / "texte-redige.md", TEXTE)
    ecrire(d / "resume.md", "r")
    ecrire(d / "transcription-brute.md", "b")
    ecrire(t / "relecture-opus-A.md", "a")
    ecrire(t / "relecture-opus-B.md", "b")
    ecrire(t / "mots.txt", "m")
    ecrire(t / "sauvegarde-horodatages" / "diapos.json", "[]")
    medias = ["audio.m4a", "video-1.mkv", "planche-01.png", "support-01.png"]
    medias += [f"{x}/{n}.png" for x in ("captures", "pages", "../images") for n in (1, 2)]
    for media in medias:
        f = t / media
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(media.encode())
    for f in d.rglob("*"):
        os.utime(f, ns=(10**18, 10**18 + 123_456_700))  # une date précise : elle doit revenir telle quelle
    ecrire(parent / "Été.pdf", "le support")
    ecrire(parent / "consignes.txt", "les consignes")
    return d


def etat(d):
    """Tout ce qui se voit d'un cours : contenus, dates, et dossiers même vides."""
    return {
        "fichiers": {c: ((d / c).read_bytes(), date) for c, (_, date) in inventaire(d).items()},
        "dossiers": sorted(f.relative_to(d).as_posix() for f in d.rglob("*") if f.is_dir()),
        "racine": sorted(f.name for f in d.iterdir()),
    }
