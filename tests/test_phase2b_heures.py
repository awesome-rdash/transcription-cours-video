"""Tests de l'heure des paragraphes : ce que l'agent note, ce qui en est gardé, et quand le texte s'allume."""

import json
import re

from banc import AvecTexte, muet
from dossier_du_cours.refuser_pivot_perime import refuser_pivot_perime
from phase2b.heures.calculer_passages import calculer
from phase2b.heures.ecrire_fiche_a_dater import ecrire_fiche
from phase2b.heures.notation_des_heures import en_heures, lire_notes
from phase2b.heures.noter_heures import noter
from phase2b.pivot.assembler_pivot import assembler
from pivot_du_cours.lire_pivot import lire_pivot
from socle.fichiers_de_donnees import ecrire, lire_json
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.decouper_en_lignes import lignes_courtes

# Dix lignes de cinq secondes, qui s'ouvrent à 00:00, 00:05… 00:45.
LIGNES = [(5 * k, 5 * k + 5, f"ligne {k}") for k in range(10)]


def allumes(notes, ordre="abc", lignes=LIGNES):
    heures, erreurs = lire_notes(notes, lignes)
    assert not erreurs, erreurs
    return [
        (debut, fin, id_[-1])
        for debut, fin, id_ in calculer(lignes, [f"d1-b{'abc'.index(x) + 1}" for x in ordre], heures)
    ]


class Calcul(AvecTexte):
    def test_rien_ne_s_allume_pendant_une_digression_sauf_si_l_on_revient_au_meme(self):
        self.assertEqual(allumes("d1-b1 : 00:00\nd1-b2 : 00:20"), [(0, 5, "1"), (20, 25, "2")])
        self.assertEqual(allumes("d1-b1 : 00:00, 00:20 à 00:30"), [(0, 35, "1")])

    def test_le_texte_ne_remonte_pas_pour_un_bref_rappel(self):
        self.assertEqual(allumes("d1-b1 : 00:00, 00:15\nd1-b2 : 00:05 à 00:10, 00:20"), [(0, 5, "1"), (5, 25, "2")])
        # Un vrai retour, plus long, est suivi.
        self.assertEqual(
            allumes("d1-b1 : 00:00, 00:15 à 00:20\nd1-b2 : 00:05 à 00:10"), [(0, 5, "1"), (5, 15, "2"), (15, 25, "1")]
        )
        # Descendre n'est pas remonter, même brièvement.
        self.assertEqual(
            allumes("d1-b1 : 00:00\nd1-b3 : 00:05\nd1-b2 : 00:10"), [(0, 5, "1"), (5, 10, "3"), (10, 15, "2")]
        )

    def test_une_ligne_partagee_se_coupe_sans_clignoter(self):
        self.assertEqual(allumes("d1-b1 : 00:05\nd1-b2 : 00:05"), [(5, 7.5, "1"), (7.5, 10, "2")])
        # Dit avant dans l'oral, écrit après : l'ordre de l'oral l'emporte.
        self.assertEqual(allumes("d1-b1 : 00:05 à 00:15\nd1-b2 : 00:00 à 00:05"), [(0, 7.5, "2"), (7.5, 20, "1")])


class Notation(AvecTexte):
    def test_aller_et_retour(self):
        notes, erreurs = lire_notes("<d1-b1> : 00:05 à 00:15, 00:40\nd1-b2 : non dit\nVoilà.", LIGNES)
        self.assertEqual((notes, erreurs), ({"d1-b1": [[5, 20], [40, 45]], "d1-b2": []}, []))
        self.assertEqual([en_heures(LIGNES, m) for m in notes.values()], ["00:05 à 00:15, 00:40", "non dit"])

    def test_une_heure_fausse_est_refusee(self):
        for note, dit in (
            ("d1-b1 : 00:06", "00:06 n'ouvre aucune ligne"),
            ("d1-b1 : 00:15 à 00:05", "ne se lit pas du début à la fin"),
            ("d1-b1 : 00:05\nd1-b1 : 00:10", "noté deux fois"),
            ("d1-b1 : je ne sais pas", "n'ouvre aucune ligne"),
        ):
            with self.subTest(note):
                self.assertIn(dit, " ".join(lire_notes(note, LIGNES)[1]))


class Lignes(AvecTexte):
    def test_coupe_aux_signes_sans_perdre_de_mot(self):
        texte = "Un deux trois, quatre cinq six sept huit neuf dix onze douze. Fin"
        lignes = lignes_courtes({"debut": 10, "fin": 22, "texte": texte})
        self.assertEqual(" ".join(x[2] for x in lignes), texte)
        self.assertEqual(lignes[0][2], "Un deux trois,")
        self.assertEqual((lignes[0][0], lignes[-1][1]), (10, 22))
        self.assertTrue(all(a[1] == b[0] for a, b in zip(lignes, lignes[1:])))
        self.assertEqual(lignes_courtes({"debut": 0, "fin": 1, "texte": ""}), [])

    def test_l_heure_des_mots_sert_quand_elle_est_connue(self):
        passage = {"debut": 0, "fin": 10, "texte": "un, deux trois"}
        self.assertEqual([x[0] for x in lignes_courtes({**passage, "mots": [0, 7, 8]})], [0, 7])
        # Un compte faux : les heures ne sont pas celles de ces mots.
        self.assertEqual(lignes_courtes({**passage, "mots": [0, 7]}), lignes_courtes(passage))


REDIGE = (
    "## Traitement\n\n{{diapo 1}}\n\nOn donne **5 mg**.\n\n- 🗣 deux fois.\n\n{{diapo 2}}\n\n🗣 Attention à la suite."
)


class Cours_date(AvecTexte):
    def passages(self, d):
        self.sortie = muet(assembler, Cours(d))[1]
        return {b["id"]: b["passages"] for x in lire_pivot(d / "pivot.json")["diapos"] for b in x["blocs"]}

    def lignes(self, d):
        fiche, _ = ecrire_fiche(Cours(d), "01")
        return re.findall(r"^\[(\S+)\]", fiche.read_text(encoding="utf-8"), re.M), fiche.read_text(encoding="utf-8")

    def test_de_la_fiche_au_pivot(self):
        d = self.preparer(REDIGE)
        self.assertEqual(set(map(str, self.passages(d).values())), {"[]"})
        self.assertIn("jamais notées", self.sortie)
        heures, fiche = self.lignes(d)
        for attendu in ("### Ce qui est dit", "<d1-b1> On donne **5 mg**.", "<d1-b2> - 🗣 deux fois.", "<d2-b1> 🗣"):
            self.assertIn(attendu, fiche)
        self.assertNotIn("Traitement", fiche)
        # Il manque un paragraphe : rien n'est gardé.
        a_corriger, _ = noter(Cours(d), "01", f"d1-b1 : {heures[0]}")
        self.assertEqual(a_corriger, ["d1-b2 : manque", "d2-b1 : manque"])
        self.assertFalse((d / "travail" / "heures" / "01.json").exists())
        a_corriger, a_regarder = noter(
            Cours(d), "01", f"d1-b1 : {heures[0]}\nd1-b2 : non dit\nd2-b1 : 00:30 à {heures[-1]}"
        )
        self.assertEqual(a_corriger, [])
        self.assertIn("d1-b2", a_regarder[0])
        with self.assertRaises(SystemExit):
            refuser_pivot_perime(d)
        passages = self.passages(d)
        self.assertEqual((passages["d1-b1"][0][0], passages["d1-b2"], passages["d2-b1"]), (0, [], [[30, 39]]))
        self.assertNotIn("Heures", self.sortie)
        self.assertEqual(ecrire_fiche(Cours(d), "01"), (None, 0))

    def test_un_paragraphe_change_garde_son_heure_ou_se_redate(self):
        d = self.preparer(REDIGE)
        noter(Cours(d), "01", "d1-b1 : 00:00\nd1-b2 : non dit\nd2-b1 : 00:30")
        avant = self.passages(d)
        # Un mot corrigé, un autre passé à la diapo voisine : les heures suivent.
        texte = REDIGE.replace("5 mg", "50 mg").replace("- 🗣 deux fois.\n\n", "") + "\n\n- 🗣 deux fois."
        ecrire(d / "travail" / "lots" / "01.redige.md", texte.replace("50 mg", "5  mg"))
        apres = self.passages(d)
        self.assertEqual((apres["d1-b1"], apres["d2-b1"], apres["d2-b2"]), (avant["d1-b1"], avant["d2-b1"], []))
        self.assertNotIn("Heures", self.sortie)
        # Un paragraphe récrit : à dater, seul, et l'heure des autres se voit dans la fiche.
        ecrire(d / "travail" / "lots" / "01.redige.md", REDIGE.replace("Attention à la suite", "Surveiller le foie"))
        self.assertEqual(self.passages(d)["d2-b1"], [])
        self.assertIn("Heures des paragraphes : 1 à noter, lots 01.", self.sortie)
        self.assertIn("<d1-b1> (déjà noté : 00:00) On donne", self.lignes(d)[1])
        self.assertEqual(
            noter(Cours(d), "01", "d2-b1 : 00:30"), ([], ["d1-b2 : « non dit », alors que 🗣 veut dire qu'il a été dit"])
        )
        self.assertEqual(self.passages(d)["d1-b1"], avant["d1-b1"])

    def test_deux_paragraphes_sur_les_memes_lignes_sont_refuses(self):
        d = self.preparer(REDIGE)
        ecrire(d / "travail" / "segments.jsonl", json.dumps({"debut": 0, "fin": 20, "texte": "mot " * 60}) + "\n")
        heures, _ = self.lignes(d)
        reponse = (
            f"d1-b1 : {heures[0]} à {heures[2]}\nd1-b2 : {heures[1]} à {heures[2]}\nd2-b1 : non dit\nd9-b1 : non dit"
        )
        a_corriger, _ = noter(Cours(d), "01", reponse)
        self.assertIn("d9-b1 : pas un paragraphe de ce lot", a_corriger)
        self.assertIn(f"d1-b1 et d1-b2 : tous les deux de {heures[1]} à {heures[2]}", a_corriger[-1])

    def test_le_texte_garde_est_celui_du_paragraphe(self):
        d = self.preparer(REDIGE)
        noter(Cours(d), "01", "d1-b1 : 00:00\nd1-b2 : non dit\nd2-b1 : 00:30")
        self.assertEqual(lire_json(d / "travail" / "heures" / "01.json")[2]["texte"], "🗣 Attention à la suite.")
