"""Tests des noms des fichiers exportés, et de leur longueur sous Windows."""

import unittest
from pathlib import Path
from unittest import mock

import banc  # noqa: F401
from dossier_du_cours.arborescence_du_cours import place_du_cours
from phase3.dossier import nommer_fichiers_export
from phase3.dossier.nommer_fichiers_export import (
    CHEMIN_MAX,
    RESERVE,
    TYPES,
    dossiers_du_cours,
    nom_fichier,
    prefixe_abrege,
    prefixe_du_dossier,
    prefixe_entier,
)

REGLE = {
    "perimetre": "IFSI",
    "arborescence": [
        {"court": "S{semestre}"},
        {"court": "UE {ue_numero}", "long": "UE {ue_numero} {ue_nom}"},
        {"court": "{type} {numero}", "long": "{type} {numero} {titre}"},
    ],
}
INFOS = {
    "titre": "Tube digestif : IPP / anti-H2 ?",
    "semestre": "3",
    "ue_numero": "2.11",
    "ue_nom": "Pharmacologie",
    "type": "CM",
    "numero": "4",
}


def cours(**infos):
    infos = {**INFOS, **infos}
    with mock.patch("dossier_du_cours.arborescence_du_cours.lire_json", return_value={"emplacements": [REGLE]}):
        return {**infos, **place_du_cours(infos)}


def dossier(longueur):
    """Un chemin de cette longueur ; il n'a pas besoin d'exister."""
    return Path("D:/" + "d" * (longueur - 3))


class Noms(unittest.TestCase):
    def test_nom_long_dans_les_fichiers_court_dans_les_dossiers(self):
        c = cours()
        prefixe = "IFSI - S3 - UE 2.11 Pharmacologie - CM 4 Tube digestif IPP anti-H2"
        self.assertEqual(prefixe_entier(c), prefixe)
        self.assertEqual(dossiers_du_cours(c), ["IFSI", "S3", "UE 2.11", "CM 4"])
        self.assertEqual(nom_fichier(prefixe, "pdf", ".pdf"), f"{prefixe} - PDF transcrit.pdf")
        # Le nom des données reste fixe : c'est par lui qu'un autre programme trouve le reste.
        for cle, fin in (("pdf", " (provisoire).x"), ("donnees", ".x"), ("audio", ".x")):
            self.assertEqual(nom_fichier("P", cle, ".x", provisoire=True), f"P - {TYPES[cle][0]}{fin}")

    def test_un_champ_absent_disparait(self):
        c = cours(semestre=None, ue_nom="", numero=None)
        self.assertEqual(prefixe_entier(c), "IFSI - UE 2.11 - CM Tube digestif IPP anti-H2")
        # Sans numéro, « CM » seul ne distinguerait pas deux cours.
        self.assertEqual(dossiers_du_cours(c), ["IFSI", "UE 2.11", "CM Tube digestif IPP anti-H2"])
        long = dossiers_du_cours(cours(numero=None, titre="mot " * 20))[-1]
        self.assertLessEqual(len(long), len("CM ") + 30)

    def test_plusieurs_fichiers_d_un_type_sont_numerotes(self):
        self.assertEqual(nom_fichier("P", "support", ".pdf", 2), "P - Support de cours 2.pdf")


class Longueurs(unittest.TestCase):
    def test_dans_le_dossier_d_export_rien_n_est_coupe(self):
        c, d = cours(), dossier(CHEMIN_MAX - 60)
        entier = prefixe_entier(c)
        self.assertGreater(len(str(d / nom_fichier(entier, "transcription", ".md"))), CHEMIN_MAX)
        with mock.patch.object(nommer_fichiers_export, "donne_un_nom_court", return_value=True):
            self.assertEqual(prefixe_du_dossier(c, d), entier)

    def test_un_disque_sans_nom_court_limite_le_chemin_entier(self):
        c = cours(titre="Un titre assez long pour être coupé à la fin d'un mot, sans perdre son sens")
        d = dossier(CHEMIN_MAX - len(prefixe_entier(c)) - RESERVE + 20)
        with mock.patch.object(nommer_fichiers_export, "donne_un_nom_court", return_value=False):
            coupe = prefixe_du_dossier(c, d)
        self.assertTrue(coupe.startswith("IFSI - S3 - UE 2.11 Pharmacologie - CM 4 Un titre assez long"), coupe)
        self.assertTrue(coupe.endswith("…"))
        self.assertLessEqual(len(str(d)) + 1 + len(coupe) + RESERVE, CHEMIN_MAX)

    def test_dossier_ou_nom_trop_long_refuse(self):
        self.assertEqual(prefixe_du_dossier(cours(), dossier(100)), prefixe_entier(cours()))
        for c, d in ((cours(), dossier(CHEMIN_MAX - 12)), (cours(titre="t" * 200), dossier(20))):
            with self.assertRaises(SystemExit) as e:
                prefixe_du_dossier(c, d)
            self.assertIn("nom d'export trop long", str(e.exception))
            self.assertIn(str(len(str(d))), str(e.exception))

    def test_ailleurs_le_titre_est_coupe_puis_l_ue_retiree_puis_c_est_refuse(self):
        titre = "Un titre assez long pour être coupé à la fin d'un mot, sans perdre son sens"
        c = cours(titre=titre, ue_nom="Pharmacologie et thérapeutiques")
        entier = prefixe_entier(c)
        juste = CHEMIN_MAX - 1 - RESERVE - len(entier)
        self.assertEqual(prefixe_abrege(c, dossier(juste)), entier)
        self.assertIn("UE 2.11 Pharmacologie et thérapeutiques - CM 4 Un titre", prefixe_abrege(c, dossier(juste + 10)))
        sans_ue = prefixe_abrege(c, dossier(juste + 60))
        self.assertTrue(sans_ue.startswith("IFSI - S3 - UE 2.11 - CM 4 Un titre assez long pour être coupé"), sans_ue)
        self.assertGreaterEqual(len(sans_ue.partition("CM 4 ")[2]), 40)
        with self.assertRaises(SystemExit) as e:
            prefixe_abrege(c, dossier(juste + 90))
        self.assertIn("chemin trop long, même abrégé", str(e.exception))
