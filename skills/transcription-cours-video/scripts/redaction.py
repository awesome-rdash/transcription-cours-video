"""Un cours et ses lots rédigés : lecture, contrôle, assemblage. Utilisé par les étapes 4 à 7."""

import re

# Renvois provisoires, le temps de la refonte : ces noms habitent maintenant dans cours/.
from cours.corrections import TYPES, a_lever, justifier, maintenus
from cours.dossier import Cours  # noqa: F401
from cours.lots import joindre  # noqa: F401
from cours.parties import SANS_DIAPO, compter_mots, decouper, titre_diapo  # noqa: F401
from cours.relecture import relecture_humaine
from socle.console import erreur
from socle.fichiers import ecrire, lire_jsonl
from socle.noms import slug
from socle.temps import hms

FIN_ENTETE = "\n---\n\n"
MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")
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
LEGENDE_ORAL = (
    "🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans marque : figure aussi sur la diapo."
)
LEGENDE_VALEUR = (
    "Gras et encadrés Attention ou Important : mise en valeur faite à la rédaction. "
    "À savoir, Pas à savoir : dit par l'intervenant."
)
LEGENDE_DOUTE = "Encadré Doute, ou ❓ dans le résumé : point resté incertain, à vérifier avant de s'en servir."
# Ici 🗣 porte sur ce que l'intervenant demande ou répond, pas sur les mots, qui peuvent être sur la diapo.
DIT_PAR_NATURE = re.compile(r"\s*\*\*(?:À savoir|Pas à savoir|Question)\*\*")
ENCADRE_DOUTE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)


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
        "Relecture": relecture_humaine(infos) if nature != "Transcription brute" else None,
        "Partage": infos.get("partage"),
    }
    puces = "\n".join(f"- **{k}** : {v}" for k, v in lignes.items() if v)
    return f"# {nature} : {infos.get('titre')}\n\n{puces}\n{FIN_ENTETE}"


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


def nombres(texte):
    """Nombres d'un texte, écrits en chiffres ou en lettres."""
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte.lower())
    chiffres = {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texte)}
    return chiffres | {NOMBRES[m] for m in re.findall(r"[a-zé]+", texte) if m in NOMBRES}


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
    source = re.sub(r"^(## .*|image : .*|support : .*|# Lot .*)$|^\[[\d:]+\]", "", source, flags=re.M)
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


def en_blocs(texte):
    """Paragraphes et puces."""
    return re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )", texte)


def controler_longueurs(texte, limite=60):
    """Paragraphes et puces trop longs pour être lus d'un coup d'œil."""
    longs = [b.split() for b in en_blocs(texte) if not b.lstrip().startswith("|") and len(b.split()) > limite]
    if not longs:
        return []
    debuts = " / ".join(" ".join(mots[:6]) + "…" for mots in longs)
    return [f"{len(longs)} paragraphe(s) ou puce(s) de plus de {limite} mots, à aérer : {debuts}"]


def mots_pleins(texte):
    """Mots qui portent le sens, sans accent ni pluriel : ceux de 4 lettres ou plus, les nombres, « pas » et « non »."""
    mots = slug(texte, None).split("-")
    return {m.rstrip("sx") for m in mots if len(m) > 3 or m.isdigit() or m in ("pas", "non")}


def controler_oral(texte, diapos, seuil=0.6):
    """Passages 🗣 dont la plupart des mots sont sur la diapo : la marque est sans doute de trop."""
    textes = {d["n"]: mots_pleins(d.get("texte") or "") for d in diapos}
    _, *suite = MARQUE.split(texte)
    problemes = []
    for n, partie in zip(map(int, suite[::2]), suite[1::2]):
        for bloc in en_blocs(partie):
            _, _, oral = bloc.partition("🗣")
            mots = mots_pleins(oral)
            if mots and not DIT_PAR_NATURE.match(oral) and len(mots & textes.get(n, set())) >= seuil * len(mots):
                problemes.append(f"diapo {n}, 🗣 sur un texte qui semble affiché : {' '.join(oral.split()[:6])}…")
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
        a_voir += [f"{redige.name} : {x}" for x in controler_longueurs(texte)]
        a_voir += [f"{redige.name} : {x}" for x in controler_oral(texte, c.diapos)]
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
