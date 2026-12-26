"""Les paragraphes du texte rédigé, et l'heure déjà notée de chacun, même s'il a été un peu corrigé ou déplacé."""

from difflib import SequenceMatcher

from socle.fichiers_de_donnees import lire_json
from texte_de_travail.decouper_en_lignes import lignes_courtes
from texte_de_travail.decouper_en_paragraphes import paragraphes_numerotes
from texte_de_travail.marques_du_texte import MARQUE
from texte_de_travail.textes_par_diapo import textes_par_diapo

# Un mot corrigé passe. Un paragraphe coupé en deux ne passe pas : son heure couvrirait aussi l'autre moitié.
RESSEMBLANCE = 0.8


def lot_de_chaque_diapo(c):
    """{diapo: « 03 »}, même pour une diapo sans texte."""
    return {
        int(n): lot.stem
        for lot, redige in zip(c.lots, c.morceaux("redige.md"))
        for n in MARQUE.findall(redige.read_text(encoding="utf-8-sig"))
    }


def blocs_du_cours(c):
    """[{id, diapo, lot, texte}], dans l'ordre du texte. Un titre de partie n'est pas dit : il n'y est pas."""
    lots = lot_de_chaque_diapo(c)
    return [
        {"id": id_, "diapo": n, "lot": lots[n], "texte": texte}
        for n, (_, redige) in textes_par_diapo(c.assemble("redige.md")).items()
        for id_, texte in paragraphes_numerotes(n, redige)
        if not texte.startswith("## ")
    ]


def lignes_par_diapo(c, lot=None):
    """{diapo: [(début, fin, texte)]} : ce qui est dit, dans tout le cours ou dans un lot."""
    lots = lot_de_chaque_diapo(c)
    return {
        d["n"]: [ligne for p in passages for ligne in lignes_courtes(p)]
        for d, passages in c.parties
        if lot in (None, lots.get(d["n"]))
    }


def heures_notees(c):
    """[{diapo, texte, moments}] : ce que les agents ont noté, lot par lot."""
    return [x for f in sorted(c.chemins.heures.glob("*.json")) for x in lire_json(f)]


def retrouver_heures(blocs, notees):
    """{id: [[début, fin]]}. [] : jamais dit. Un paragraphe absent du résultat reste à dater."""
    libres, trouvees = list(notees), {}

    def meme_texte(b, x):
        return x["texte"] == b["texte"]

    def ressemble(b, x):
        return SequenceMatcher(None, x["texte"], b["texte"], autojunk=False).ratio() >= RESSEMBLANCE

    # Le texte exact d'abord, pour tous : un voisin qui ressemble ne doit pas prendre son heure.
    for ecart, convient in ((0, meme_texte), (1, meme_texte), (0, ressemble)):
        for b in blocs:
            if b["id"] in trouvees:
                continue
            pareils = (x for x in libres if abs(x["diapo"] - b["diapo"]) <= ecart and convient(b, x))
            if x := next(pareils, None):
                libres.remove(x)
                trouvees[b["id"]] = x["moments"]
    return trouvees


def rangs_dits(lignes, moments):
    """Rang des lignes que couvrent ces moments. Le milieu décide : l'heure notée peut être arrondie."""
    return [k for k, (debut, fin, _) in enumerate(lignes) if any(a <= (debut + fin) / 2 < b for a, b in moments)]
