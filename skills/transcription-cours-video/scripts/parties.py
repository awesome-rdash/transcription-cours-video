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
DE_ZERO_A_SEIZE = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize"
NOMBRES = {mot: str(n) for n, mot in enumerate(DE_ZERO_A_SEIZE.split())}
NOMBRES |= {
    "une": "1",
    "vingt": "20",
    "trente": "30",
    "quarante": "40",
    "cinquante": "50",
    "soixante": "60",
    "cent": "100",
    "mille": "1000",
}
SANS_DIAPO = 600  # secondes par partie quand la vidéo n'a pas de diapo
RESERVE_SUPPORT = " (diffère par endroits de ce qui était projeté : l'image fait foi)"
LEGENDE_ORAL = (
    "🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans marque : figure aussi sur la diapo."
)
LEGENDE_VALEUR = (
    "Gras et encadrés Attention ou Important : mise en valeur faite à la rédaction. À retenir : dit par l'intervenant."
)
LEGENDE_DOUTE = "Encadré Doute, ou ❓ dans le résumé : point resté incertain, à vérifier avant de s'en servir."
ENCADRE_DOUTE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)


def decouper(segments, diapos):
    """Range chaque passage sous la diapo affichée au milieu du passage."""
    if not diapos:
        fin = segments[-1]["fin"] if segments else 0
        diapos = [
            {"n": i + 1, "debut": i * SANS_DIAPO, "titre": f"Partie {i + 1}", "image": None}
            for i in range(int(fin // SANS_DIAPO) + 1)
        ]
    parties, k = [(d, []) for d in diapos], 0
    for s in segments:
        milieu = (s["debut"] + s["fin"]) / 2
        while k + 1 < len(diapos) and diapos[k + 1]["debut"] <= milieu:
            k += 1
        parties[k][1].append(s)
    return parties


def compter_mots(segments):
    return sum(len(s["texte"].split()) for s in segments)


def en_lots(parties, mots_max):
    """Regroupe des parties entières, sans dépasser `mots_max` mots ni 15 diapos par lot."""
    lots, mots = [], 0
    for p in parties:
        n = compter_mots(p[1])
        if not lots or mots + n > mots_max or len(lots[-1]) >= 15:
            lots.append([])
            mots = 0
        lots[-1].append(p)
        mots += n
    return lots


def entete(infos, transcription, nature):
    def ensemble(*morceaux, separateur=" "):
        return separateur.join(m for m in morceaux if m)

    modele = ensemble(transcription.get("logiciel"), transcription.get("modele"))
    redaction = ensemble(infos.get("redaction_modele"), infos.get("redaction_effort"))
    lignes = {
        "Titre": infos.get("titre"),
        "Intervenant": infos.get("intervenant"),
        "Date de la vidéo": infos.get("date_video"),
        "Durée": hms(infos["duree"]) if infos.get("duree") else None,
        "Page de la vidéo": infos.get("lien"),
        "Transcription": ensemble((transcription.get("date") or "")[:10], modele, separateur=" · "),
        "Rédaction": redaction if nature != "Transcription brute" else None,
        "Partage": infos.get("partage"),
    }
    puces = "\n".join(f"- **{k}** : {v}" for k, v in lignes.items() if v)
    return f"# {nature} : {infos.get('titre')}\n\n{puces}\n{FIN_ENTETE}"


def titre_diapo(d):
    return f"{d['n']}. {d.get('titre') or 'Diapo sans titre'} ({hms(d['debut'])})"


def remplacer_marques(texte, diapos):
    """{{diapo N}} devient le titre de la diapo et son image."""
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
            t = t[m.end() :].strip()
        titres = re.findall(r"^## .+", t, re.M)
        dernier = titres[-1].strip() if titres else dernier
        sortie.append(t)
    return "\n\n".join(sortie) + "\n"


class Cours:
    """Un dossier de cours et tout ce que les scripts y ont écrit."""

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
        """NN.redige.md, NN.resume.md ou NN.corrections.jsonl de chaque lot, qu'ils existent ou non."""
        return [f.with_name(f"{f.stem}.{suffixe}") for f in self.lots]

    def corrections(self):
        toutes = [c for f in self.morceaux("corrections.jsonl") for c in lire_jsonl(f)]
        return sorted(toutes, key=lambda c: c["t"])

    def assemble(self, suffixe):
        return joindre(f.read_text(encoding="utf-8-sig") for f in self.morceaux(suffixe))


def horodater(segments):
    return [f"[{hms(s['debut'])}] {s['texte']}" for s in segments]


def decrire_diapo(d):
    """Ce que le rédacteur doit savoir de la diapo avant de lire ce qui a été dit."""
    lignes = [f"## diapo {d['n']} · {hms(d['debut'])} · {d.get('titre') or 'sans titre'}"]
    if d.get("image"):
        lignes.append(f"image : {d['image']}")
    if s := d.get("support"):
        reserve = "" if s["pris"] == "page" else RESERVE_SUPPORT
        lignes.append(f"support : {s['fichier']}, page {s['page']}{reserve}")
    if d.get("texte"):
        lignes.append("texte de la diapo : " + " / ".join(x.strip() for x in d["texte"].splitlines() if x.strip()))
    return lignes


def ecrire_lots(c, mots_max):
    """Écrit transcription-brute.md, puis un fichier par lot à rédiger."""
    if c.transcription.get("etat") != "fini":
        erreur("transcription pas terminée : relancer transcrire.py lancer.")
    if any(f.exists() for f in c.morceaux("redige.md")):
        erreur("des lots sont déjà rédigés : un nouveau découpage les décalerait. Les déplacer d'abord.")
    corps = "\n".join(f"## {titre_diapo(d)}\n\n" + "".join(f"{x}\n" for x in horodater(segs)) for d, segs in c.parties)
    ecrire(c.dossier / "transcription-brute.md", entete(c.infos, c.transcription, "Transcription brute") + corps)
    for f in c.lots:
        f.unlink()
    lots = en_lots(c.parties, mots_max)
    for n, lot in enumerate(lots, 1):
        lignes = [f"# Lot {n:02d} sur {len(lots):02d}", ""]
        for d, segs in lot:
            lignes += [*decrire_diapo(d), *horodater(segs), ""]
        ecrire(c.travail / "lots" / f"{n:02d}.md", "\n".join(lignes))
    print(f"{len(lots)} lots, {len(c.parties)} diapos ou parties, {compter_mots(c.segments)} mots.")


def justifier(correction):
    """Justification, suivie des sources consultées."""

    def citer(s):
        titre = f"[{s['titre']}]({s['lien']})" if s.get("lien") else s["titre"]
        return titre + (f", {s['page']}" if s.get("page") else "")

    sources = " ; ".join(map(citer, correction.get("sources") or []))
    return " ".join(x for x in (correction.get("justification"), sources and f"Source : {sources}.") if x)


def tableau_corrections(corrections):
    blocs = []
    for type_, titre in TYPES.items():
        lignes = [x for x in corrections if x["type"] == type_]
        blocs.append(f"## {titre} ({len(lignes)})\n")
        if not lignes:
            blocs.append("Aucun.\n")
            continue
        blocs.append("| Moment | Sujet | Entendu | Retenu | Justification | Décision |\n|---|---|---|---|---|---|")
        for x in ({**x, "justification": justifier(x)} for x in lignes):
            champs = [str(x.get(k) or "") for k in ("sujet", "origine", "correction", "justification", "decision")]
            cases = [hms(x["t"]), *(v.replace("|", "\\|").replace("\n", " ") for v in champs)]
            blocs.append("| " + " | ".join(cases) + " |")
        blocs.append("")
    return "\n".join(blocs)


def legende(c, redige):
    """Explique seulement les marques qui servent dans ce texte."""
    lignes = []
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    if any(d.get("image") for d in c.diapos):
        lignes.append(LEGENDE_ORAL)
    if "**" in redige:
        lignes.append(LEGENDE_VALEUR)
    if a_lever(c):
        lignes.append("⚠ : à vérifier dans la vidéo.")
    if maintenus(c.corrections()):
        lignes.append(LEGENDE_DOUTE)
    return "".join(f"{x}\n\n" for x in lignes)


def assembler(c):
    """Réunit les lots rédigés en texte-redige.md, resume.md et corrections.md."""
    manquants = [f.name for s in ("redige.md", "resume.md") for f in c.morceaux(s) if not f.exists()]
    if manquants or not c.lots:
        erreur("il manque : " + (", ".join(manquants) or "les lots"))
    corrections = c.corrections()
    for x in corrections:
        if x.get("type") not in TYPES:
            erreur(f"type de correction inconnu : {x}")
    try:
        redige = remplacer_marques(c.assemble("redige.md"), c.diapos)
    except ValueError as e:
        erreur(str(e))
    documents = {
        "texte-redige.md": ("Texte rédigé", legende(c, redige) + redige),
        "resume.md": ("Résumé", c.assemble("resume.md")),
        "corrections.md": ("Corrections", tableau_corrections(corrections)),
    }
    for nom, (nature, contenu) in documents.items():
        ecrire(c.dossier / nom, entete(c.infos, c.transcription, nature) + contenu)
    print("Écrits :", ", ".join(documents))


def a_lever(c):
    """Doutes et écarts sans décision, dans l'ordre du cours : leur numéro sert à y répondre."""
    return [x for x in c.corrections() if x["type"] in ("doute", "ecart") and not x.get("decision")]


def maintenus(corrections):
    """Points présentés à la personne mais restés incertains : le PDF les signale par une icône."""
    return [x for x in corrections if str(x.get("decision") or "").lower().startswith("doute maintenu")]


def lever(c, decisions):
    """Note les décisions dans les fichiers de corrections. Rend le nombre de points encore ouverts."""
    ouverts = a_lever(c)
    for numero, decision in decisions.items():
        if not (numero.isdigit() and 1 <= int(numero) <= len(ouverts)) or not str(decision).strip():
            erreur(f"point {numero} inconnu ou décision vide : rien n'est noté.")

    def cle(correction):
        return json.dumps(correction, sort_keys=True)

    choisis = {cle(ouverts[int(n) - 1]): str(d).strip() for n, d in decisions.items()}
    for f in c.morceaux("corrections.jsonl"):
        lignes = lire_jsonl(f)
        if any(cle(x) in choisis for x in lignes):
            lignes = [{**x, "decision": choisis[cle(x)]} if cle(x) in choisis else x for x in lignes]
            ecrire(f, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes))
    return len(ouverts) - len(choisis)


def nombres(texte):
    """Nombres d'un texte, écrits en chiffres ou en lettres."""
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte.lower())
    chiffres = {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texte)}
    return chiffres | {NOMBRES[m] for m in re.findall(r"[a-zé]+", texte) if m in NOMBRES}


def lister_points(points):
    for n, x in enumerate(points, 1):
        nature = "Doute" if x["type"] == "doute" else "Écart"
        sujet = x.get("sujet") or "autre"
        print(f"{n}. [{hms(x['t'])}] {nature} ({sujet}) : entendu « {x['origine']} ». {justifier(x)}")
    print(f"{len(points)} point(s) à trancher.")


def controler_doutes(texte, corrections):
    """Chaque doute ouvert a sa marque ⚠, chaque doute maintenu son encadré, et l'inverse."""
    problemes = []
    if mal := [m for m in re.findall(r"\[⚠[^\]]*\]", texte) if not DOUTE.fullmatch(m)]:
        problemes.append(f"marques mal écrites {mal}")
    ouverts = {hms(x["t"]) for x in corrections if x["type"] == "doute" and not x.get("decision")}
    if seuls := set(DOUTE.findall(texte)) ^ ouverts:
        problemes.append(f"marques ⚠ sans doute ouvert, ou doutes ouverts sans marque : {sorted(seuls)}")
    encadres, gardes = len(ENCADRE_DOUTE.findall(texte)), len(maintenus(corrections))
    if encadres != gardes:
        problemes.append(f"{encadres} encadré(s) **Doute** pour {gardes} décision(s) « doute maintenu »")
    return problemes


def controler_nombres(texte, source, corrections, diapos):
    """Un nombre absent de la source a pu être inventé ; un nombre non repris, perdu."""
    problemes = []
    source = re.sub(r"^(## .*|image : .*|# Lot .*)$|^\[[\d:]+\]", "", source, flags=re.M)
    justifies = nombres(
        " ".join(str(x.get(k) or "") for x in corrections for k in ("origine", "correction", "decision"))
    )
    titres = nombres(" ".join(d.get("titre") or "" for d in diapos))
    sans_marques = DOUTE.sub("", MARQUE.sub("", texte))
    if ajoutes := nombres(sans_marques) - nombres(source) - justifies - titres:
        problemes.append(f"nombres absents de la source : {sorted(ajoutes)}")
    en_chiffres = nombres(re.sub(r"[a-zé]+", " ", source.lower()))
    if perdus := en_chiffres - nombres(texte) - justifies:
        problemes.append(f"nombres de la source non repris : {sorted(perdus)}")
    return problemes


def controler_diapos(c, vues):
    """Chaque diapo est citée une fois, dans l'ordre, et son image existe."""
    problemes = []
    attendues = [d["n"] for d in c.diapos]
    if vues != attendues:
        manque = sorted(set(attendues) - set(vues))
        trop = sorted({n for n in vues if vues.count(n) > 1 or n not in attendues})
        if manque or trop:
            problemes.append(f"diapos : manquantes {manque}, en trop {trop}")
        else:
            problemes.append("diapos dans le désordre")
    images = [d["image"] for d in c.diapos if d.get("image")]
    return problemes + [f"image absente : {i}" for i in images if not (c.dossier / i).exists()]


def controler(c):
    """Erreurs à corriger, puis points à regarder (un nombre écrit autrement n'est pas une faute)."""
    erreurs, a_voir = [], []
    vues, mots_redige = [], 0
    for lot, redige, corr in zip(c.lots, c.morceaux("redige.md"), c.morceaux("corrections.jsonl")):
        if not redige.exists():
            erreurs.append(f"{redige.name} manque")
            continue
        texte, corrections = redige.read_text(encoding="utf-8-sig"), lire_jsonl(corr)
        mots_redige += len(texte.split())
        vues += [int(n) for n in MARQUE.findall(texte)]
        erreurs += [f"{redige.name} : {x}" for x in controler_doutes(texte, corrections)]
        source = lot.read_text(encoding="utf-8")
        a_voir += [f"{redige.name} : {x}" for x in controler_nombres(texte, source, corrections, c.diapos)]
    erreurs += controler_diapos(c, vues)
    mots = compter_mots(c.segments)
    if mots and mots_redige / mots < 0.25:
        a_voir.append("texte rédigé très court : moins d'un quart de l'oral, des informations ont pu être perdues")
    print(f"{mots} mots dits, {mots_redige} mots rédigés ({100 * mots_redige / max(mots, 1):.0f} %).")
    for titre, liste in (("À CORRIGER", erreurs), ("À REGARDER", a_voir)):
        print(f"\n{titre} : {len(liste)}")
        print("\n".join(f"- {x}" for x in liste))
    return not erreurs


def echantillon(c, n, graine):
    """Passages au hasard, avec leur contexte et le lot où les retrouver."""
    longs = [i for i, s in enumerate(c.segments) if len(s["texte"].split()) >= 12]
    choisis = sorted(random.Random(graine).sample(longs, min(n, len(longs))))
    lot_de = {}
    for f in c.lots:
        for numero in re.findall(r"^## diapo (\d+) ", f.read_text(encoding="utf-8"), re.M):
            lot_de[int(numero)] = f.stem
    diapo_de = {id(s): d["n"] for d, segs in c.parties for s in segs}
    for k, i in enumerate(choisis, 1):
        s = c.segments[i]
        numero = diapo_de[id(s)]
        contexte = " ".join(x["texte"] for x in c.segments[max(i - 1, 0) : i + 2])
        print(f"{k}. [{hms(s['debut'])}] diapo {numero}, travail/lots/{lot_de.get(numero, '??')}.redige.md")
        print(f"   passage : {s['texte']}")
        print(f"   contexte : {contexte}\n")


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = ["decouper", "assembler", "controler", "a-lever", "lever", "echantillon"]
    analyseur.add_argument("action", choices=actions)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--mots", type=int, default=1800)
    analyseur.add_argument("--n", type=int, default=10)
    analyseur.add_argument("--graine", type=int)
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "decouper":
        ecrire_lots(c, args.mots)
    elif args.action == "assembler":
        assembler(c)
    elif args.action == "controler":
        sys.exit(0 if controler(c) else 1)
    elif args.action == "a-lever":
        lister_points(a_lever(c))
    elif args.action == "lever":
        reste = lever(c, json.load(sys.stdin))
        print(f"Décisions notées. Reste {reste} point(s) à trancher.", end=" ")
        print("Mettre le texte rédigé en accord, puis relancer « controler ».")
    else:
        echantillon(c, args.n, args.graine)


if __name__ == "__main__":
    main()
