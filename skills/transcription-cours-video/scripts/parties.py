"""Découpe la transcription, assemble et contrôle les documents rédigés.

    parties.py decouper    <cours> [--mots 1800]   transcription-brute.md et travail/lots/NN.md
    parties.py assembler   <cours>                 texte-redige.md, resume.md, corrections.md
    parties.py controler   <cours>                 diapos, liens, marques, chiffres
    parties.py a-lever     <cours>                 doutes et écarts que la personne doit trancher
    parties.py lever       <cours> < {"1": "décision", ...}   note ses décisions
    parties.py echantillon <cours> [--n 10]        passages au hasard, à retrouver dans le texte rédigé
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

from commun import ecrire, erreur, hms, lire_json, lire_jsonl

FIN_ENTETE = "\n---\n\n"
MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")
TYPES = {"correction": "Corrections", "doute": "Incertitudes", "ecart": "Écarts avec la ressource"}
NOMBRES = {m: str(n) for n, m in enumerate(
    "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split())}
NOMBRES |= {"une": "1", "vingt": "20", "trente": "30", "quarante": "40", "cinquante": "50", "soixante": "60", "cent": "100", "mille": "1000"}


def decouper(segments, diapos):
    """Range chaque passage sous la diapo affichée au milieu du passage."""
    if not diapos:
        fin = segments[-1]["fin"] if segments else 0
        diapos = [{"n": i + 1, "debut": i * 600, "titre": f"Partie {i + 1}", "image": None} for i in range(int(fin // 600) + 1)]
    parties, k = [(d, []) for d in diapos], 0
    for s in segments:
        milieu = (s["debut"] + s["fin"]) / 2
        while k + 1 < len(diapos) and diapos[k + 1]["debut"] <= milieu:
            k += 1
        parties[k][1].append(s)
    return parties


def en_lots(parties, mots_max):
    lots, mots = [], 0
    for p in parties:
        n = sum(len(s["texte"].split()) for s in p[1])
        if not lots or mots + n > mots_max or len(lots[-1]) >= 15:
            lots.append([])
            mots = 0
        lots[-1].append(p)
        mots += n
    return lots


def entete(infos, transcription, nature):
    modele = " ".join(x for x in [transcription.get("logiciel"), transcription.get("modele")] if x)
    redaction = " ".join(x for x in [infos.get("redaction_modele"), infos.get("redaction_effort")] if x)
    lignes = [
        ("Titre", infos.get("titre")), ("Intervenant", infos.get("intervenant")), ("Date de la vidéo", infos.get("date_video")),
        ("Durée", hms(infos["duree"]) if infos.get("duree") else None), ("Page de la vidéo", infos.get("lien")),
        ("Transcription", " · ".join(x for x in [(transcription.get("date") or "")[:10], modele] if x)),
        ("Rédaction", redaction if nature != "Transcription brute" else None), ("Partage", infos.get("partage")),
    ]
    return f"# {nature} : {infos.get('titre')}\n\n" + "\n".join(f"- **{k}** : {v}" for k, v in lignes if v) + "\n" + FIN_ENTETE


def titre_diapo(d):
    return f"{d['n']}. {d.get('titre') or 'Diapo sans titre'} ({hms(d['debut'])})"


def remplacer_marques(texte, diapos):
    par_n = {d["n"]: d for d in diapos}

    def bloc(m):
        d = par_n.get(int(m[1]))
        if d is None:
            raise ValueError(f"diapo {m[1]} inconnue")
        alt = re.sub(r"[\[\]]", "", d.get("titre") or f"Diapo {d['n']}")
        return f"### {titre_diapo(d)}" + (f"\n\n![{alt}]({d['image']})" if d.get("image") else "")
    return MARQUE.sub(bloc, texte)


def joindre(textes):
    """Met les lots bout à bout ; une partie qui continue ne répète pas son titre."""
    sortie, dernier = [], None
    for t in textes:
        t = t.strip()
        m = re.match(r"## .+", t)
        if m and m[0].strip() == dernier:
            t = t[m.end():].strip()
        titres = re.findall(r"^## .+", t, re.M)
        dernier = titres[-1].strip() if titres else dernier
        sortie.append(t)
    return "\n\n".join(sortie) + "\n"


class Cours:
    def __init__(self, dossier):
        self.dossier = Path(dossier)
        self.travail = self.dossier / "travail"
        self.infos = lire_json(self.travail / "infos.json")
        if self.infos is None:
            erreur("indiquer un dossier créé par cours.py.")
        self.transcription = lire_json(self.travail / "transcription.json", {})
        self.segments = lire_jsonl(self.travail / "segments.jsonl")
        self.parties = decouper(self.segments, lire_json(self.travail / "diapos.json", []))
        self.diapos = [d for d, _ in self.parties]
        self.lots = sorted(f for f in (self.travail / "lots").glob("*.md") if re.fullmatch(r"\d+", f.stem))

    def morceaux(self, suffixe):
        return [f.with_name(f"{f.stem}.{suffixe}") for f in self.lots]

    def corrections(self):
        return sorted((c for f in self.morceaux("corrections.jsonl") for c in lire_jsonl(f)), key=lambda c: c["t"])


def ecrire_lots(c, mots_max):
    if c.transcription.get("etat") != "fini":
        erreur("transcription pas terminée : relancer transcrire.py lancer.")
    if any(f.exists() for f in c.morceaux("redige.md")):
        erreur("des lots sont déjà rédigés : un nouveau découpage les décalerait. Les déplacer d'abord.")
    corps = "\n".join(f"## {titre_diapo(d)}\n\n" + "".join(f"[{hms(s['debut'])}] {s['texte']}\n" for s in segs) for d, segs in c.parties)
    ecrire(c.dossier / "transcription-brute.md", entete(c.infos, c.transcription, "Transcription brute") + corps)
    for f in c.lots:
        f.unlink()
    lots = en_lots(c.parties, mots_max)
    for n, lot in enumerate(lots, 1):
        lignes = [f"# Lot {n:02d} sur {len(lots):02d}", ""]
        for d, segs in lot:
            lignes += [f"## diapo {d['n']} · {hms(d['debut'])} · {d.get('titre') or 'sans titre'}"]
            if d.get("image"):
                lignes.append(f"image : {d['image']}")
            if s := d.get("support"):
                lignes.append(f"support : {s['fichier']}, page {s['page']}" + ("" if s["pris"] == "page" else " (diffère par endroits de ce qui était projeté : l'image fait foi)"))
            if d.get("texte"):
                lignes.append("texte de la diapo : " + " / ".join(x.strip() for x in d["texte"].splitlines() if x.strip()))
            lignes += [f"[{hms(s['debut'])}] {s['texte']}" for s in segs] + [""]
        ecrire(c.travail / "lots" / f"{n:02d}.md", "\n".join(lignes))
    print(f"{len(lots)} lots, {len(c.parties)} diapos ou parties, {sum(len(s['texte'].split()) for s in c.segments)} mots.")


def tableau_corrections(corrections):
    blocs = []
    for type_, titre in TYPES.items():
        lignes = [x for x in corrections if x["type"] == type_]
        blocs.append(f"## {titre} ({len(lignes)})\n")
        if not lignes:
            blocs.append("Aucun.\n")
            continue
        blocs.append("| Moment | Sujet | Entendu | Retenu | Justification | Décision |\n|---|---|---|---|---|---|")
        for x in lignes:
            cases = [hms(x["t"]), *(str(x.get(k) or "").replace("|", "\\|").replace("\n", " ") for k in ("sujet", "origine", "correction", "justification", "decision"))]
            blocs.append("| " + " | ".join(cases) + " |")
        blocs.append("")
    return "\n".join(blocs)


def assembler(c):
    manquants = [f.name for s in ("redige.md", "resume.md") for f in c.morceaux(s) if not f.exists()]
    if manquants or not c.lots:
        erreur("il manque : " + (", ".join(manquants) or "les lots"))
    corrections = c.corrections()
    for x in corrections:
        if x.get("type") not in TYPES:
            erreur(f"type de correction inconnu : {x}")
    redige = joindre(f.read_text(encoding="utf-8-sig") for f in c.morceaux("redige.md"))
    try:
        redige = remplacer_marques(redige, c.diapos)
    except ValueError as e:
        erreur(str(e))
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    legende = "" if not any(d.get("image") for d in c.diapos) else "🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans marque : figure aussi sur la diapo.\n\n"
    if a_lever(c):
        legende += "⚠ : à vérifier dans la vidéo.\n\n"
    ecrire(c.dossier / "texte-redige.md", entete(c.infos, c.transcription, "Texte rédigé") + legende + redige)
    resume = joindre(f.read_text(encoding="utf-8-sig") for f in c.morceaux("resume.md"))
    ecrire(c.dossier / "resume.md", entete(c.infos, c.transcription, "Résumé") + resume)
    ecrire(c.dossier / "corrections.md", entete(c.infos, c.transcription, "Corrections") + tableau_corrections(corrections))
    print("Écrits : texte-redige.md, resume.md, corrections.md")


def a_lever(c):
    """Doutes et écarts sans décision, dans l'ordre du cours : leur numéro sert à y répondre."""
    return [x for x in c.corrections() if x["type"] in ("doute", "ecart") and not x.get("decision")]


def lever(c, decisions):
    ouverts = a_lever(c)
    for numero, decision in decisions.items():
        if not (numero.isdigit() and 1 <= int(numero) <= len(ouverts)) or not str(decision).strip():
            erreur(f"point {numero} inconnu ou décision vide : rien n'est noté.")
    choisis = {json.dumps(ouverts[int(n) - 1], sort_keys=True): str(d).strip() for n, d in decisions.items()}
    for f in c.morceaux("corrections.jsonl"):
        lignes = lire_jsonl(f)
        if any(json.dumps(x, sort_keys=True) in choisis for x in lignes):
            lignes = [{**x, "decision": choisis[json.dumps(x, sort_keys=True)]} if json.dumps(x, sort_keys=True) in choisis else x for x in lignes]
            ecrire(f, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes))
    return len(ouverts) - len(choisis)


def nombres(texte):
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte.lower())
    chiffres = {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texte)}
    return chiffres | {NOMBRES[m] for m in re.findall(r"[a-zé]+", texte) if m in NOMBRES}


def controler(c):
    """Erreurs à corriger, puis points à regarder (un nombre écrit autrement n'est pas une faute)."""
    erreurs, a_voir = [], []
    vues, mots_redige = [], 0
    for lot, redige, corr in zip(c.lots, c.morceaux("redige.md"), c.morceaux("corrections.jsonl")):
        if not redige.exists():
            erreurs.append(f"{redige.name} manque")
            continue
        texte, source = redige.read_text(encoding="utf-8-sig"), lot.read_text(encoding="utf-8")
        mots_redige += len(texte.split())
        vues += [int(n) for n in MARQUE.findall(texte)]
        corrections = lire_jsonl(corr)
        doutes = {hms(x["t"]) for x in corrections if x["type"] == "doute" and not x.get("decision")}
        marques = set(DOUTE.findall(texte))
        if mal := [m for m in re.findall(r"\[⚠[^\]]*\]", texte) if not DOUTE.fullmatch(m)]:
            erreurs.append(f"{redige.name} : marques mal écrites {mal}")
        if seuls := marques ^ doutes:
            erreurs.append(f"{redige.name} : marques ⚠ sans doute ouvert, ou doutes ouverts sans marque : {sorted(seuls)}")
        sans_marques = DOUTE.sub("", MARQUE.sub("", texte))
        source_nette = re.sub(r"^(## .*|image : .*|# Lot .*)$|^\[[\d:]+\]", "", source, flags=re.M)
        justifies = nombres(" ".join(str(x.get(k) or "") for x in corrections for k in ("origine", "correction", "decision")))
        titres = nombres(" ".join(d.get("titre") or "" for d in c.diapos))
        if ajoutes := nombres(sans_marques) - nombres(source_nette) - justifies - titres:
            a_voir.append(f"{redige.name} : nombres absents de la source : {sorted(ajoutes)}")
        chiffres_source = {n for n in nombres(re.sub(r"[a-zé]+", " ", source_nette.lower()))}
        if perdus := chiffres_source - nombres(texte) - justifies:
            a_voir.append(f"{redige.name} : nombres de la source non repris : {sorted(perdus)}")
    attendues = [d["n"] for d in c.diapos]
    if vues != attendues:
        manque, trop = sorted(set(attendues) - set(vues)), sorted({n for n in vues if vues.count(n) > 1 or n not in attendues})
        erreurs.append(f"diapos : manquantes {manque}, en trop {trop}" if manque or trop else "diapos dans le désordre")
    erreurs += [f"image absente : {d['image']}" for d in c.diapos if d.get("image") and not (c.dossier / d["image"]).exists()]
    mots = sum(len(s["texte"].split()) for s in c.segments)
    if mots and mots_redige / mots < 0.25:
        a_voir.append("texte rédigé très court : moins d'un quart de l'oral, des informations ont pu être perdues")
    print(f"{mots} mots dits, {mots_redige} mots rédigés ({100 * mots_redige / max(mots, 1):.0f} %).")
    for titre, liste in (("À CORRIGER", erreurs), ("À REGARDER", a_voir)):
        print(f"\n{titre} : {len(liste)}")
        print("\n".join(f"- {x}" for x in liste))
    return not erreurs


def echantillon(c, n, graine):
    longs = [i for i, s in enumerate(c.segments) if len(s["texte"].split()) >= 12]
    choisis = sorted(random.Random(graine).sample(longs, min(n, len(longs))))
    lot_de = {}
    for f in c.lots:
        for numero in re.findall(r"^## diapo (\d+) ", f.read_text(encoding="utf-8"), re.M):
            lot_de[int(numero)] = f.stem
    diapo_de = {id(s): d["n"] for d, segs in c.parties for s in segs}
    for k, i in enumerate(choisis, 1):
        s = c.segments[i]
        contexte = " ".join(x["texte"] for x in c.segments[max(i - 1, 0):i + 2])
        numero = diapo_de[id(s)]
        print(f"{k}. [{hms(s['debut'])}] diapo {numero}, travail/lots/{lot_de.get(numero, '??')}.redige.md\n   passage : {s['texte']}\n   contexte : {contexte}\n")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["decouper", "assembler", "controler", "a-lever", "lever", "echantillon"])
    a.add_argument("dossier")
    a.add_argument("--mots", type=int, default=1800)
    a.add_argument("--n", type=int, default=10)
    a.add_argument("--graine", type=int)
    a = a.parse_args()
    c = Cours(a.dossier)
    if a.action == "decouper":
        ecrire_lots(c, a.mots)
    elif a.action == "assembler":
        assembler(c)
    elif a.action == "controler":
        sys.exit(0 if controler(c) else 1)
    elif a.action == "a-lever":
        points = a_lever(c)
        for n, x in enumerate(points, 1):
            print(f"{n}. [{hms(x['t'])}] {'Doute' if x['type'] == 'doute' else 'Écart'} ({x.get('sujet') or 'autre'}) : entendu « {x['origine']} ». {x.get('justification') or ''}")
        print(f"{len(points)} point(s) à trancher.")
    elif a.action == "lever":
        print(f"Décisions notées. Reste {lever(c, json.load(sys.stdin))} point(s) à trancher. Mettre le texte rédigé en accord, puis relancer « controler ».")
    else:
        echantillon(c, a.n, a.graine)
