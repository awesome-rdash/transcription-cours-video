"""pivot.json : tout ce qu'un export doit savoir d'un cours, en un seul fichier (references/formats/pivot-json.md)."""

from pathlib import Path

from dossier_du_cours.dossier_des_regles import dossier_des_regles
from phase2b.controles.controler_lots_rediges import relever
from phase2b.heures.calculer_passages import passages_du_cours
from phase2b.pivot.calculer_etat_provisoire import calculer_etat
from phase2b.pivot.choisir_champs_publics import champs_publics, garder, source_publique
from phase2b.pivot.numeroter_parties import numeroter_parties
from pivot_du_cours.lire_pivot import FORMAT
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json
from texte_de_travail.corrections_jsonl import TYPES, maintenus
from texte_de_travail.decouper_en_paragraphes import paragraphes_numerotes
from texte_de_travail.marques_du_texte import LEGENDE_DOUTE, LEGENDE_ECART
from texte_de_travail.passages_par_diapo import diapo_au_moment
from texte_de_travail.profil_de_regles import profil_du_cours
from texte_de_travail.textes_par_diapo import textes_par_diapo

# Ressemblance à partir de laquelle la page trouvée est la bonne, même si l'image montrée est celle de la vidéo.
NOTE_SURE = 0.9


def correction_publique(x):
    champs = {k: x.get(k) for k in ("t", "type", "sujet", "origine", "correction", "justification", "decision")}
    return {
        **champs,
        "sources": list(map(source_publique, x.get("sources") or [])),
        "ecart_source": x.get("ecart_source"),
    }


def point_public(x):
    """Un doute ou un écart, tel qu'il se montre à sa diapo."""
    c = correction_publique(x)
    etat = "ouvert" if not c["decision"] else "maintenu" if maintenus([x]) else "tranché"
    return {
        **{k: c[k] for k in ("t", "type", "sujet", "justification", "decision", "sources")},
        "etat": etat,
        "entendu": c["origine"],
        "recommandation": x.get("recommandation"),
    }


def support_public(support):
    if not support:
        return None
    sure = support.get("pris") == "page" or (support.get("note") or 0) >= NOTE_SURE
    return {**garder(support, ["fichier", "page", "pris"]), "page_sure": sure}


def diapos_publiques(c, corrections):
    textes, points = textes_par_diapo(c.assemble("redige.md")), [x for x in corrections if x["type"] != "correction"]
    diapos = []
    for d, segments in c.parties:
        titres, texte = textes[d["n"]]
        diapos.append(
            {
                **{k: d.get(k) for k in ("n", "titre", "debut", "image")},
                "support": support_public(d.get("support")),
                "parties": titres,
                "texte": texte,
                "points": [point_public(x) for x in points if diapo_au_moment(c.diapos, x["t"]) is d],
                "paroles": [[s["debut"], s["fin"], s["texte"]] for s in segments],
            }
        )
    return diapos


def copier_logo(c):
    """Le logo est ailleurs sur la machine : une copie dans images/ suit le cours, sans son chemin."""
    logo = Path(c.infos["logo"]).expanduser() if c.infos.get("logo") else None
    if not logo or not logo.is_file():
        return None
    copie = c.chemins.images / f"logo{logo.suffix}"
    copie.write_bytes(logo.read_bytes())
    return c.chemins.relatif(copie)


def fichiers_du_cours(c):
    """Les entrées du cours qui existent, par leur chemin depuis son dossier."""

    def presents(fichiers):
        return [c.chemins.relatif(f) for f in fichiers if f.exists()]

    fichiers = {
        "audio": next(iter(presents(c.chemins.audios())), None),
        "video": presents(c.chemins.videos()),
        "support": presents(sorted(c.chemins.support.glob("*"))),
        "documents": presents(sorted(c.chemins.documents.glob("*"))),
        "sous_titres": presents(c.chemins.sous_titres_origine()),
        "texte_des_documents": next(iter(presents([c.chemins.ressource])), None),
        "image_de_l_organisme": copier_logo(c),
    }
    return garder(fichiers, fichiers)


def explications_du_profil(profil):
    signe, sens = profil.repere_oral
    return {
        "reperes": [garder(e, ["genre", "mot", "sens", "ancien"]) for e in profil.tous_les_encadres],
        "explications": {
            "repere_oral": {"signe": signe, "sens": sens},
            "gras": profil.gras,
            "legendes": {**profil.legendes, "doute": LEGENDE_DOUTE, "ecart": LEGENDE_ECART},
            "a_savoir": profil.a_savoir,
        },
    }


def blocs(diapo, passages):
    """Les paragraphes, et quand chacun est dit. Pas daté ou jamais dit : aucun passage, jamais d'heure devinée."""
    numerotes = paragraphes_numerotes(diapo["n"], diapo["texte"])
    return [{"id": id_, "texte": texte, "passages": passages.get(id_, [])} for id_, texte in numerotes]


def pivot(c):
    corrections, champs = c.corrections(), champs_publics(c)
    diapos = diapos_publiques(c, corrections)
    passages, _ = passages_du_cours(c)
    resume = numeroter_parties(diapos, c.assemble("resume.md"))
    return {
        "format": FORMAT,
        "id": c.infos["id"],
        "profil": dossier_des_regles(c.infos).name,
        "etat": calculer_etat(c),
        **champs,
        "redaction": {**champs["redaction"], "lots": len(c.lots)},
        **explications_du_profil(profil_du_cours(c.infos)),
        "fichiers": fichiers_du_cours(c),
        "resume": resume,
        "diapos": [{**d, "blocs": blocs(d, passages)} for d in diapos],
        "corrections": [correction_publique(x) for x in corrections],
    }


def raison_de_ne_pas_l_ecrire(c):
    if not c.infos.get("relecture_modele"):
        return "relecture complète par Opus pas notée (« relecture_modele »)"
    _, erreurs, _ = relever(c)
    if erreurs:
        return f"{len(erreurs)} point(s) à corriger, que le contrôle liste"
    return None


def ecrire_pivot(c):
    """Rend la raison de ne pas l'avoir écrit, ou None. L'ancien est alors retiré : il ne dit plus le texte actuel."""
    chemin, raison = c.chemins.pivot, raison_de_ne_pas_l_ecrire(c)
    if raison:
        chemin.unlink(missing_ok=True)
    else:
        ecrire_json(chemin, pivot(c))
    return raison


def assembler(c):
    """Vérifie que rien ne manque, puis réunit les lots rédigés."""
    manquants = [f.name for s in ("redige.md", "resume.md") for f in c.morceaux(s) if not f.exists()]
    if manquants or not c.lots:
        resume = " Le résumé s'écrit après la relecture complète." if any("resume" in m for m in manquants) else ""
        erreur("il manque : " + (", ".join(manquants) or "les lots") + "." + resume)
    for x in c.corrections():
        if x.get("type") not in TYPES:
            erreur(f"type de correction inconnu : {x}")
    if raison := ecrire_pivot(c):
        erreur(f"pivot.json pas écrit : {raison}. Corriger, puis relancer l'assemblage.")
    print("Écrit : pivot.json.")
    dire_les_heures(c)


def dire_les_heures(c):
    """Le document reste juste sans elles : seul le site s'en sert. Rien ne bloque."""
    _, a_dater = passages_du_cours(c)
    if a_dater is None:
        print("Heures des paragraphes : jamais notées pour ce cours.")
    elif a_dater:
        lots = ", ".join(dict.fromkeys(b["lot"] for b in a_dater))
        print(f"Heures des paragraphes : {len(a_dater)} à noter, lots {lots}. Les noter, puis relancer l'assemblage.")
