"""Ce que contient une vidéo, en quelques lignes : diapos et paroles par tranche de cinq minutes."""

from mise_en_forme.personnes_du_cours import intervenants, noms
from socle.fichiers_de_donnees import lire_json
from socle.horodatages_affiches import hms
from texte_de_travail.contenu_du_cours import Cours

TRANCHE = 300  # secondes
DIAPOS = 5  # titres montrés par tranche : les premiers et les derniers


def court(texte, longueur):
    return " ".join((texte or "").split())[:longueur]


def diapos_connues(c):
    """[(début, titre)] : les diapos extraites, sinon les horodatages de la plateforme."""
    extraites = lire_json(c.chemins.diapos)
    if extraites is None:
        extraites = (lire_json(c.chemins.horodatages) or {}).get("diapos") or []
    trouvees = [(d.get("debut", d.get("t")), court(d.get("titre") or d.get("texte"), 50)) for d in extraites]
    return [(t, titre) for t, titre in trouvees if titre]


def titres(diapos, debut, fin):
    uniques = list(dict.fromkeys(titre for t, titre in diapos if debut <= t < fin))
    if len(uniques) > DIAPOS:
        uniques = [*uniques[: DIAPOS - 2], "…", *uniques[-2:]]
    return " / ".join(uniques) or "(pas de nouvelle diapo)"


def etat_du_contenu(c):
    if c.infos.get("extraits"):
        return "cours recomposé"
    if c.infos.get("repartie_dans"):
        return "déjà répartie"
    return "contenu déjà vérifié" if c.infos.get("contenu_verifie") else "contenu à vérifier"


def apercu(dossier):
    c = Cours(dossier)
    diapos, transcrite = diapos_connues(c), c.transcription.get("etat") == "fini"
    dernier = max([s["fin"] for s in c.segments[-1:]] + [t for t, _ in diapos[-1:]], default=0)
    duree = max(c.infos.get("duree") or 0, c.transcription.get("duree_audio") or 0, dernier)
    reperes = [
        c.infos.get("date_video"),
        hms(duree),
        noms(intervenants(c.infos)),
        "transcrite" if transcrite else "PAS TRANSCRITE : diapos seulement",
        etat_du_contenu(c),
    ]
    lignes = [f"# {c.infos.get('titre')}", str(c.dossier), " · ".join(x for x in reperes if x)]
    for debut in range(0, max(int(duree), 1), TRANCHE):
        ligne = f"{hms(debut)} | {titres(diapos, debut, debut + TRANCHE)}"
        if transcrite:
            dit = next((s["texte"] for s in c.segments if debut <= s["debut"] < debut + TRANCHE), None)
            ligne += f" | « {court(dit, 120)} »" if dit else " | (aucune parole)"
        lignes.append(ligne)
    if transcrite and c.segments:
        lignes.append(f"{hms(c.segments[-1]['fin'])} | dernière phrase | « {court(c.segments[-1]['texte'], 120)} »")
    return "\n".join(lignes)
