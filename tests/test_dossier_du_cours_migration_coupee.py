"""Tests de la migration coupée à chaque geste sur le disque : elle se reprend, et elle s'annule."""

import contextlib
import os
import shutil
from unittest import mock

from ancien_cours import ancien_cours, etat
from banc import AvecDossier
from dossier_du_cours import sauvegarder_petits_fichiers
from dossier_du_cours.annuler_migration import annuler
from dossier_du_cours.migrer_ancien_rangement import migrer
from dossier_du_cours.nettoyer_anciens_produits import nettoyer
from dossier_du_cours.sauvegarder_petits_fichiers import ouvrir_sauvegarde
from socle.fichiers_de_donnees import ecrire

GESTES = [(os, x) for x in ("rename", "replace", "link", "unlink", "mkdir", "rmdir", "fsync")] + [(shutil, "copy2")]


class Coupure(BaseException):
    """Comme un processus tué : aucun « except » du code ne la voit."""


@contextlib.contextmanager
def couper(geste, apres):
    """Arrête tout au geste numéro `geste`, juste avant ou juste après l'avoir fait."""
    fait = 0

    def compter(vrai):
        def remplacant(*a, **k):
            nonlocal fait
            if fait + 1 == geste and not apres:
                raise Coupure
            rendu = vrai(*a, **k)  # un geste raté n'a rien fait : il ne compte pas
            fait += 1
            if fait == geste:
                raise Coupure
            return rendu

        return remplacant

    with contextlib.ExitStack() as pile:
        for module, nom in GESTES:
            vrai = getattr(module, nom) if nom != "fsync" else lambda f: None  # lent, et sans effet ici
            pile.enter_context(mock.patch.object(module, nom, compter(vrai)))
        yield


class Coupee(AvecDossier):
    def neuf(self):
        self.n = getattr(self, "n", 0) + 1
        return ancien_cours(self.tmp / str(self.n))

    def migrer(self, d):
        with mock.patch.object(sauvegarder_petits_fichiers, "MAISON", d.parent):
            self.assertNotIn("pas gardé", str(migrer(d, "IFSI", lambda: ouvrir_sauvegarde({}))))

    def annuler(self, d):
        self.assertIn(annuler(d), ([], ["pas migré : rien à annuler"]))

    def a_chaque_geste(self, preparer, agir, verifier):
        """`verifier` reçoit un cours neuf, préparé puis coupé à un geste ; tous les gestes y passent."""
        for apres in (False, True):
            geste = 1
            while True:
                d = self.neuf()
                preparer(d)
                try:
                    with couper(geste, apres):
                        agir(d)
                    break  # plus rien à couper
                except Coupure:
                    with self.subTest(geste=geste, apres=apres):
                        verifier(d)
                geste += 1
            self.assertGreater(geste, 10)

    def comparer(self, d, attendu):
        def sans_dates_des_ecrits(vu):
            """Ce que la migration écrit porte l'heure du passage : seul son contenu se compare."""
            ecrits = ("fiche.json", "exports.json", "sources/diapos.json")
            return {**vu, "fichiers": {c: x[0] if c in ecrits else x for c, x in vu["fichiers"].items()}}

        def sans_liens(vu):  # leur date est celle du support, refait à chaque cours d'essai
            fichiers = {c: x[0] if "/support/" in c or "/documents/" in c else x for c, x in vu["fichiers"].items()}
            return {**vu, "fichiers": fichiers}

        self.assertEqual(sans_liens(sans_dates_des_ecrits(etat(d))), sans_liens(sans_dates_des_ecrits(attendu)))

    def test_appliquer_coupe_se_reprend(self):
        d = self.neuf()
        self.migrer(d)
        migre = etat(d)

        def reprendre(d):
            self.migrer(d)
            self.comparer(d, migre)

        self.a_chaque_geste(lambda d: None, self.migrer, reprendre)

    def test_appliquer_coupe_s_annule(self):
        avant = etat(self.neuf())

        def revenir(d):
            self.annuler(d)
            self.assertEqual(etat(d), avant)

        self.a_chaque_geste(lambda d: None, self.migrer, revenir)

    def test_annuler_coupe_se_reprend_ou_se_remigre(self):
        avant = etat(self.neuf())
        d = self.neuf()
        self.migrer(d)
        migre = etat(d)

        def finir(d):
            self.annuler(d)
            self.assertEqual(etat(d), avant)

        def remigrer(d):
            self.migrer(d)
            self.comparer(d, migre)

        for suite in (finir, remigrer):
            self.a_chaque_geste(self.migrer, self.annuler, suite)

    def test_nettoyer_coupe_se_reprend_et_s_annule(self):
        avant = etat(self.neuf())

        def preparer(d):
            self.migrer(d)
            ecrire(d / "pivot.json", "{}")

        def ranger(d):
            nettoyer(d)
            self.assertFalse((d / "texte-redige.md").exists())
            revenir(d)

        def revenir(d):
            (d / "pivot.json").unlink()
            self.annuler(d)
            self.assertEqual(etat(d), avant)

        for suite in (ranger, revenir):
            self.a_chaque_geste(preparer, nettoyer, suite)
