"""Tests de l'heure des paragraphes : quel paragraphe est dit, et quand."""

import re
import unittest

import banc  # noqa: F401  (le chemin des scripts)
from phase2b.pivot.caler_blocs import blocs, caler


def heures(texte, *paroles):
    """Les passages de chaque paragraphe. Chaque parole dure dix secondes."""
    dits = [[10 * i, 10 * i + 10, p] for i, p in enumerate(paroles)]
    return [b["passages"] for b in blocs({"n": 3, "texte": texte, "paroles": dits})]


LISTE = """Le traitement comprend :
- parfois des **corticoïdes** per os ;
- la nutrition, 🗣 contre la dénutrition.

🗣 Les corticoïdes sont iatrogènes : ostéoporose et diabète."""


class Calage(unittest.TestCase):
    def test_un_complement_dit_au_milieu_de_la_liste_et_ecrit_apres(self):
        trouve = heures(
            LISTE,
            "Alors le traitement, ça comprend",
            "parfois des corticoïdes per os",
            "mais c'est iatrogène, ça donne ostéoporose et diabète",
            "et puis la nutrition, contre la dénutrition",
        )
        self.assertEqual(trouve, [[[0, 10]], [[10, 20]], [[30, 40]], [[20, 30]]])

    def test_un_paragraphe_dit_en_deux_fois(self):
        trouve = heures(
            "L'aspirine bloque les plaquettes.\n\nLe clopidogrel aussi, autrement.",
            "l'aspirine agit sur les plaquettes",
            "vous voyez, l'aspirine",
            "le clopidogrel aussi mais autrement, le clopidogrel",
            "je reviens sur les plaquettes et l'aspirine qui les bloque",
        )
        self.assertEqual(trouve, [[[0, 20], [30, 40]], [[20, 30]]])

    def test_jamais_d_heure_inventee(self):
        # Écrit sur la diapo seulement ; paroles sans rapport ; diapo muette ; titre de partie.
        self.assertEqual(heures("Le foie.\n\nNumérotation plaquettaire.", "bon, le foie, le foie"), [[[0, 10]], []])
        self.assertEqual(heures("Le foie.", "vous m'entendez bien ?"), [[]])
        self.assertEqual(heures("Le foie."), [[]])
        self.assertEqual(heures("", "le foie"), [])
        self.assertEqual(heures("## 2. Cancer\n\nLe cancer du sein.", "le cancer"), [[], [[0, 10]]])
        self.assertEqual(caler([], ["le foie"]), [None])

    def test_une_parole_sans_mot_connu_ne_coupe_pas_le_passage(self):
        self.assertEqual(heures("Le foie.\n\nLa rate.", "le foie", "voilà voilà", "ce foie"), [[[0, 30]], []])

    def test_les_blocs_redonnent_le_texte(self):
        trouve = blocs({"n": 3, "texte": LISTE, "paroles": []})
        self.assertEqual([b["id"] for b in trouve], ["d3-b1", "d3-b2", "d3-b3", "d3-b4"])
        self.assertEqual(re.sub(r"\s", "", "".join(b["texte"] for b in trouve)), re.sub(r"\s", "", LISTE))
