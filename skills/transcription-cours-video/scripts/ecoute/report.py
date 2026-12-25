"""Report dans les fichiers du cours de ce que la personne a écrit dans la page d'écoute."""

import difflib
from datetime import datetime

from cours.corrections import a_lever
from cours.dossier import fiche_du_cours
from ecoute.deplacement import lies
from ecoute.etat import lire_etat, numero
from mise_en_forme.mention_relecture_humaine import relecture_humaine
from redaction.decisions import lever
from socle.console import erreur
from socle.fichiers import ecrire, ecrire_json
from socle.temps import hms
from texte_de_travail.blocs_modifiables import morceaux, remplacer
from texte_de_travail.marques_du_texte import MARQUE

RETOURS = "retours.md"  # dans travail/ : ce que « reprendre » a affiché, pour une reprise coupée


def retours_a_integrer(c):
    """Reportés par « reprendre », mais le texte n'a pas été assemblé depuis : la reprise a été coupée."""
    retours, pivot = c.travail / RETOURS, c.dossier / "pivot.json"
    return retours.exists() and (not pivot.exists() or retours.stat().st_mtime > pivot.stat().st_mtime)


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


def trier(c, etat):
    """({bloc: ligne du bilan}, blocs en conflit), dans l'ordre du cours."""
    lignes, conflits = {}, set()
    diapo = c.diapos[0]
    par_n = {d["n"]: d for d in c.diapos}
    for lot in c.lots:
        for rang, morceau in enumerate(morceaux(lot)):
            if (m := MARQUE.fullmatch(morceau)) and int(m[1]) in par_n:
                diapo = par_n[int(m[1])]
            nom = f"{lot.stem}:{rang}"
            if not (bloc := etat["blocs"].get(nom)):
                continue
            lignes[nom] = {**bloc, "bloc": nom, "diapo": diapo["n"], "t": diapo["debut"]}
            if rang % 2 or morceau.strip() not in (bloc["avant"], bloc["texte"]):  # `texte` : reprise coupée
                conflits.add(nom)
    for nom in [n for n in etat["blocs"] if n not in lignes]:
        lignes[nom] = {**etat["blocs"][nom], "bloc": nom, "diapo": "?", "t": 0}
        conflits.add(nom)
    # Reporter un seul côté d'un déplacement perdrait le passage, ou l'écrirait deux fois.
    return lignes, conflits | {b for nom in conflits for b in lies(etat, nom)}


def reporter(c, etat):
    """Écrit les blocs modifiés dans les lots. Rend (reportés, en conflit) ; un conflit n'est jamais écrit."""
    lignes, conflits = trier(c, etat)
    for lot in c.lots:
        parties, change = morceaux(lot), False
        for rang, morceau in enumerate(parties):
            nom = f"{lot.stem}:{rang}"
            if nom in lignes and nom not in conflits and morceau.strip() == lignes[nom]["avant"]:
                parties[rang], change = remplacer(morceau, lignes[nom]["texte"]), True
        if change:
            ecrire(lot.with_name(f"{lot.stem}.redige.md"), "".join(parties))
    return [x for n, x in lignes.items() if n not in conflits], [x for n, x in lignes.items() if n in conflits]


def deplaces(etat, reportes):
    """Les déplacements reportés, avec la diapo de départ et celle d'arrivée."""
    lieux = {x["bloc"]: x for x in reportes}
    return [
        (lieux[d["de"]], lieux[d["vers"]], d["passage"])
        for d in etat["deplacements"]
        if d["de"] in lieux and d["vers"] in lieux
    ]


def noter_reponses(c, etat):
    """Les réponses deviennent les décisions de l'étape 6. Rend les points notés."""
    ouverts = a_lever(c)
    decisions = {str(i): etat["reponses"][numero(x)] for i, x in enumerate(ouverts, 1) if numero(x) in etat["reponses"]}
    if decisions:
        lever(c, decisions)
    return [(ouverts[int(i) - 1], decision) for i, decision in decisions.items()]


def bilan(reportes, conflits, notes, deplacements, pour_claude):
    lignes = [f"PASSAGES DÉPLACÉS : {len(deplacements)}"]
    for de, vers, passage in deplacements:
        trajet = f"de la diapo {de['diapo']} (bloc {de['bloc']}) à la diapo {vers['diapo']} (bloc {vers['bloc']})"
        lignes += [f"\n[{hms(de['t'])}] {trajet}", passage]
    lignes.append("")
    for titre, liste in (("TEXTES MODIFIÉS", reportes), ("CONFLITS, PAS REPORTÉS", conflits)):
        lignes.append(f"{titre} : {len(liste)}")
        for x in liste:
            lignes += [f"\n[{hms(x['t'])}] diapo {x['diapo']}, bloc {x['bloc']}", montrer(x["avant"], x["texte"])]
        lignes.append("")
    lignes.append(f"NOTES POUR CLAUDE : {len(pour_claude)}")
    for x in pour_claude:
        lignes += [f"\n[{hms(x['t'])}] diapo {x['diapo']}", x["texte"]]
    lignes.append("")
    lignes.append(f"RÉPONSES NOTÉES : {len(notes)}")
    lignes += [f"[{hms(x['t'])}] entendu « {x['origine']} » : {decision}" for x, decision in notes]
    return "\n".join(lignes) + "\n"


def reprendre(c, par):
    if not (c.travail / "ecoute.json").exists():
        erreur("aucune écoute commencée pour ce cours.")
    etat = lire_etat(c)
    reportes, conflits = reporter(c, etat)
    notes = noter_reponses(c, etat)
    etat["blocs"] = {x["bloc"]: {"avant": x["avant"], "texte": x["texte"]} for x in conflits}
    deplacements = deplaces(etat, reportes)
    etat["deplacements"] = [d for d in etat["deplacements"] if {d["de"], d["vers"]} & etat["blocs"].keys()]
    pour_claude = [
        {"diapo": d["n"], "t": d["debut"], "texte": etat["notes"][str(d["n"])]}
        for d in c.diapos
        if str(d["n"]) in etat["notes"]
    ]
    etat["notes"], etat["notes_reprises"] = {}, [*etat.get("notes_reprises", []), *pour_claude]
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
    nouvelle = (c.infos.get("relecture_humaine") or {}).get("ecoutees", 0) != len(etat["ecoutees"])
    c.infos["relecture_humaine"] = relecture if etat["ecoutees"] else None
    ecrire_json(fiche, c.infos)

    retours = bilan(reportes, conflits, notes, deplacements, pour_claude)
    print(retours)
    if reportes or conflits or notes or pour_claude or nouvelle:
        fichier = c.travail / RETOURS
        deja = fichier.read_text(encoding="utf-8") if retours_a_integrer(c) else ""
        ecrire(fichier, f"{deja}# Retours du {relecture['date']}\n\n{retours}\n")
    print(f"Points encore à trancher : {len(a_lever(c))}")
    print(f"Mention dans les fichiers : {relecture_humaine(c.infos)}.")
    if etat["ecoutees"] and not par:
        print("Nom inconnu : le demander, puis relancer avec --par.")
    if conflits:
        print("Conflit : le texte a changé pendant l'écoute, ici ou à l'autre bout d'un passage déplacé.")
        print("Reporter à la main, avec son accord, les deux côtés d'un déplacement ensemble,")
        print(
            "puis retirer ce bloc de « blocs » dans travail/ecoute.json : tant qu'il y est, le cours reste provisoire."
        )
