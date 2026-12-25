"""Tests de ce qu'une source dit d'un point : contrôlé, porté par le pivot, écrit dans les corrections."""

import json

from banc import AvecTexte, muet
from cours.dossier import Cours
from phase3.markdown.ecrire_fichiers_markdown import fichiers_markdown
from redaction.controles.ensemble import controler

REDIGE = "{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"


class Apport(AvecTexte):
    def cours(self, *sources):
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "ecart_source": False}
        point |= {"justification": "La diapo dit 10 mg.", "sources": list(sources)}
        return self.preparer(REDIGE, json.dumps(point) + "\n", id=f"essai:{len(str(sources))}")

    def test_un_titre_et_un_apport_court(self):
        for source, attendu in (
            ({"titre": "HAS, 2023", "apport": "a" * 400}, None),
            ({"titre": "HAS, 2023"}, None),  # cours fait avant ce champ
            ({"titre": "HAS, 2023", "apport": "a" * 401}, "« apport » de 401 caractères"),
            ({"apport": "10 mg"}, "source sans « titre »"),
        ):
            with self.subTest(source=source):
                ok, sortie = muet(controler, Cours(self.cours(source)))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À CORRIGER : 0", sortie)

    def test_du_pivot_aux_corrections(self):
        une = {"titre": "HAS, 2023", "page": "p. 12", "apport": "la dose est **10 mg**."}
        pivot = self.pivot(self.cours(une, {"titre": "Collège, 2022"}))
        self.assertNotIn("complements", pivot)
        points = [p for d in pivot["diapos"] for p in d["points"]] + pivot["corrections"]
        self.assertEqual([p["sources"] for p in points], [[une, {"titre": "Collège, 2022"}]] * len(points))
        self.assertTrue(points)
        ecrit = fichiers_markdown(pivot)["corrections"]
        self.assertIn("La diapo dit 10 mg.", ecrit)
        self.assertIn("HAS, 2023, p. 12 : la dose est **10 mg**", ecrit)
