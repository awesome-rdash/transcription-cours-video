"""Le texte rédigé, rangé par page du support pour les cartes (references/formats/cours-pour-les-cartes.md)."""

import re

from mise_en_forme.personnes_du_cours import intervenants, noms
from phase3.cartes.noter_points_non_tranches import noter_point
from phase3.diapos_exportees.choisir_diapos_exportees import diapos_exportees, points_ouverts
from phase3.diapos_exportees.titrer_diapo_exportee import page_sure, titre_dans_les_cartes

DEBUT = "Début du cours"
PAGE_NON_SURE = "Page non sûre."
DOUTE = re.compile(r"[ \t]*\[⚠ à vérifier, [\d:]+\]")


def cours_pour_cartes(pivot, nom_du_support, pages):
    diapos = diapos_exportees(pivot["diapos"])
    rangs = ranger_par_page(diapos)
    blocs, repere, partie = [entete(pivot, nom_du_support, pages, any(rangs))], None, DEBUT
    for d, page in zip(diapos, rangs):
        partie, *_ = [*reversed(d["parties"]), partie]
        for suite, (titre, texte) in enumerate(morceaux(d["texte"])):
            partie = titre or partie
            nouveau = f"## {f'p. {page}' if page else 'Page inconnue'} — {partie}"
            if nouveau != repere:
                blocs.append(repere := nouveau)
            lignes = [f"### {titre_dans_les_cartes(d)}{' (suite)' if suite else ''}"]
            if page and not page_sure(d):
                lignes.append(PAGE_NON_SURE)
            blocs.append("\n".join([*lignes, *([texte] if texte else [])]))
        blocs += map(noter_point, points_ouverts(d))
    return "\n\n".join(blocs) + "\n"


def ranger_par_page(diapos):
    """La page de chaque diapo ; pas sûre, celle de la diapo d'avant, ou la première connue. Aucune : des None."""
    rangs = [page_sure(d) for d in diapos]
    courante = next((p for p in rangs if p), None)
    return [courante := p or courante for p in rangs]


def morceaux(texte):
    """[(partie ouverte ici, texte)] : une partie peut s'ouvrir sans que la diapo change."""
    avant, *suite = re.split(r"^## (.+)$", DOUTE.sub("", texte), flags=re.M)
    decoupe = [(None, avant.strip()), *((t, x.strip()) for t, x in zip(suite[::2], suite[1::2]))]
    return decoupe[1:] if suite and not decoupe[0][1] else decoupe


def entete(pivot, nom_du_support, pages, avec_pages):
    cours, provisoire = pivot["cours"], pivot["etat"]["version"] == "provisoire"
    video = f"Vidéo du {cours['date_video']}" if cours.get("date_video") else ""
    origine = ", ".join(x for x in (video, noms(intervenants(cours))) if x)
    sans_page = (
        f"« {PAGE_NON_SURE} » : le texte est rangé avec la diapo d'avant ; citer la minute, pas la page."
        if avec_pages
        else "« Page inconnue » : aucune page du support n'a été reconnue ; citer la minute, pas la page."
    )
    return "\n".join(
        [
            f"Cours : {cours['titre']}. Texte rédigé de l'oral, version {'provisoire' if provisoire else 'définitive'}."
            + (f" {origine}." if origine else ""),
            f"Pages : rang de la page dans « {nom_du_support} » ({pages} pages), pas le numéro imprimé. "
            "Minutes : début de la diapo dans la vidéo.",
            "🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans 🗣 : aussi sur la diapo.",
            "[NON TRANCHÉ] : deux versions s'opposent, ou l'écoute est incertaine. Le fait visé va au rapport ; aucune "
            "des versions n'entre dans l'inventaire ni dans une carte. Le reste de la diapo sert normalement.",
            sans_page,
        ]
    )
