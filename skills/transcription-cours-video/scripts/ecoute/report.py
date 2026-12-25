"""Report dans les fichiers du cours de ce que la personne a écrit dans la page d'écoute."""

import difflib
from datetime import datetime

from cours.corrections import a_lever
from cours.dossier import fiche_du_cours
from cours.relecture import relecture_humaine
from ecoute.blocs import morceaux, remplacer
from ecoute.etat import lire_etat, numero
from redaction.decisions import lever
from redaction.marques import MARQUE
from socle.console import erreur
from socle.fichiers import ecrire, ecrire_json
from socle.temps import hms

RETOURS = "retours.md"  # dans travail/ : ce que « reprendre » a affiché, pour une reprise coupée


def retours_a_integrer(c):
    """Reportés par « reprendre », mais le texte n'a pas été assemblé depuis : la reprise a été coupée."""
    retours, texte = c.travail / RETOURS, c.dossier / "texte-redige.md"
    return retours.exists() and (not texte.exists() or retours.stat().st_mtime > texte.stat().st_mtime)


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
        lever(c, decisions)
    return [(ouverts[int(i) - 1], decision) for i, decision in decisions.items()]


def bilan(reportes, conflits, notes):
    lignes = []
    for titre, liste in (("TEXTES MODIFIÉS", reportes), ("CONFLITS, PAS REPORTÉS", conflits)):
        lignes.append(f"{titre} : {len(liste)}")
        for x in liste:
            lignes += [f"\n[{hms(x['t'])}] diapo {x['diapo']}, bloc {x['bloc']}", montrer(x["avant"], x["texte"])]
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

    retours = bilan(reportes, conflits, notes)
    print(retours)
    if reportes or conflits or notes or nouvelle:
        fichier = c.travail / RETOURS
        deja = fichier.read_text(encoding="utf-8") if retours_a_integrer(c) else ""
        ecrire(fichier, f"{deja}# Retours du {relecture['date']}\n\n{retours}\n")
    print(f"Points encore à trancher : {len(a_lever(c))}")
    print(f"Mention dans les fichiers : {relecture_humaine(c.infos)}.")
    if etat["ecoutees"] and not par:
        print("Nom inconnu : le demander, puis relancer avec --par.")
    if conflits:
        print("Conflit : le texte a changé pendant l'écoute. Reporter à la main, avec son accord,")
        print("puis retirer ce bloc de « blocs » dans travail/ecoute.json : il bloque le PDF et la livraison.")
