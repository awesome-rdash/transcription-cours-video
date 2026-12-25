"""Tests de l'outil de migration, par ses commandes : simuler, appliquer, verifier, annuler, nettoyer."""

import subprocess
import sys
import unicodedata
from importlib import import_module
from pathlib import Path
from unittest import mock

from ancien_cours import TEXTE, ancien_cours, etat
from banc import AvecDossier, muet
from dossier_du_cours import registre_des_cours, travaux_en_cours
from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.fiche_du_cours import completer
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json

SAUVEGARDES = MAISON / "migrations"


class AvecAncienCours(AvecDossier):
    def setUp(self):
        super().setUp()
        self.d = ancien_cours(self.tmp / "UE")
        self.inscrire(self.d)
        self.avant = etat(self.d)
        silence = mock.patch.object(travaux_en_cours, "processus_python", return_value=[])
        silence.start()
        self.addCleanup(silence.stop)
        self.addCleanup((MAISON / "reglages.json").unlink, missing_ok=True)

    def inscrire(self, *dossiers):
        ecrire_json(registre_des_cours.REGISTRE, {f"essai:{n}": {"dossier": str(d)} for n, d in enumerate(dossiers, 1)})

    def commande(self, *arguments):
        """Rend (code de sortie, ce qui est affiché)."""

        def main():
            with self.assertRaises(SystemExit) as e:
                import_module("0-migrer-cours").main()
            return e.exception.code

        with mock.patch.object(sys, "argv", ["0-migrer-cours.py", *map(str, arguments)]):
            return muet(main)

    def reussir(self, *arguments):
        code, sortie = self.commande(*arguments)
        self.assertEqual(code, 0, sortie)
        return sortie

    def echouer(self, *arguments):
        code, sortie = self.commande(*arguments)
        self.assertNotEqual(code, 0, sortie)
        return f"{sortie}{code}"

    def fiche(self):
        return lire_json(self.d / "fiche.json")


class Commandes(AvecAncienCours):
    def test_simuler_n_ecrit_rien_nulle_part(self):
        def tout():
            return {f: f.stat().st_mtime_ns for racine in (self.tmp, MAISON) for f in racine.rglob("*")}

        avant = tout()
        sortie = self.reussir()
        self.assertEqual(tout(), avant)
        for dit in (
            "niveau 3, périmètre aucun",
            "vers sources/ : audio.m4a, captures, horodatages.json, pages, planche-N.png, ressource.md, "
            "support-N.png, video-N.mkv",
            "récrits : sources/diapos.json, exports.json, fiche.json",
            "sources/support/Été.pdf",
            "sources/documents/consignes.txt",
            "laissés en place : travail/mots.txt, travail/relecture-opus-X.md (2), travail/sauvegarde-horodatages",
        ):
            self.assertIn(dit, sortie)

    def test_appliquer_range_tout_et_verifier_le_confirme(self):
        audio = (self.d / "travail" / "audio.m4a").stat()
        self.reussir("appliquer")
        fiche = self.fiche()
        gardes = ("titre", "id", "relecture_modele", "contenu_verifie", "champ_inconnu")
        self.assertEqual({k: fiche.pop(k) for k in gardes}["champ_inconnu"], {"a": [1]})
        gens = [{"nom": "Anne Martin", "statut": "Dr"}]
        self.assertEqual(fiche, {"intervenants": gens, "profil": "cours-ifsi", "niveau": 3})
        self.assertEqual(lire_json(self.d / "exports.json"), {"pdf": "oui", "livraisons": ["L"]})
        range_ = chemins_du_cours(self.d)
        ici = range_.audios()[0].stat()
        self.assertEqual((ici.st_ino, ici.st_mtime_ns), (audio.st_ino, audio.st_mtime_ns))  # renommé, pas copié
        for d in lire_json(range_.diapos):
            for chemin in (d["image"], d["support"]["capture"], d["support"]["image"]):
                self.assertTrue((self.d / chemin).exists(), chemin)
        self.assertTrue((range_.support / "Été.pdf").samefile(self.d.parent / "Été.pdf"))
        restent = {"lots", "mots.txt", "sauvegarde-horodatages", "segments.jsonl", "transcription.json"}
        self.assertEqual({f.name for f in range_.travail.iterdir() if "relecture" not in f.name}, restent)
        self.assertIn("fait", self.reussir("verifier"))
        self.assertIn("déjà migré", self.reussir("appliquer"))

    def test_annuler_rend_le_dossier_octet_pour_octet(self):
        self.reussir("appliquer")
        self.assertNotIn("pas comme avant", self.reussir("annuler"))
        self.assertEqual(etat(self.d), self.avant)
        self.assertTrue((self.d.parent / "Été.pdf").exists())
        # Migrer de nouveau fait une autre sauvegarde.
        deja = set(SAUVEGARDES.iterdir())
        self.reussir("appliquer")
        self.assertEqual(len(set(SAUVEGARDES.iterdir()) - deja), 1)
        self.reussir("annuler")
        self.assertEqual(etat(self.d), self.avant)

    def test_un_conflit_empeche_tout_le_cours_et_pas_les_autres(self):
        autre = ancien_cours(self.tmp / "UE2", id="essai:2")
        self.inscrire(self.d, autre)
        for chemin in ("sources/audio.m4a", "sources/support/Été.pdf"):
            with self.subTest(chemin):
                ecrire(self.d / chemin, "là")
                avant = etat(self.d)
                for action in ("simuler", "appliquer"):
                    self.assertIn(f"existe déjà : {chemin}", self.echouer(action))
                self.assertEqual(etat(self.d), avant)
                self.assertTrue((autre / "fiche.json").exists())
                (self.d / chemin).unlink()

    def test_des_retours_d_ecoute_pas_reportes_arretent_ce_cours(self):
        ecrire_json(self.d / "travail" / "ecoute.json", {"notes": {"1": "x"}})
        self.assertIn("retours d'écoute pas reportés", self.echouer("appliquer"))
        self.assertFalse((self.d / "migration.json").exists())

    def test_un_travail_en_cours_arrete_tout(self):
        # L'ancien nom aussi : une copie du skill d'avant le renommage peut encore tourner.
        commande = r'"C:\x\python.exe" "C:\y\3-transcrire-audio.py" lancer c'
        with mock.patch.object(travaux_en_cours, "processus_python", return_value=[(1, commande)]):
            for action in ("appliquer", "annuler", "nettoyer-anciens-produits"):
                self.assertIn("3-transcrire-audio.py (processus 1)", self.echouer(action))
        with mock.patch.object(travaux_en_cours, "processus_python", side_effect=OSError("refusé")):
            self.assertIn("impossible de voir", self.echouer("appliquer"))
        self.assertEqual(etat(self.d), self.avant)

    def test_annuler_refuse_si_le_cours_a_change_puis_garde_les_deux_versions(self):
        self.reussir("appliquer")
        lot = self.d / "travail" / "lots" / "01.redige.md"
        ecrire(lot, "corrigé depuis")
        completer(self.d, {"numero": "4"})
        ecrire(self.d / "travail" / "note.md", "nouvelle")
        apres = etat(self.d)
        sortie = self.echouer("annuler")
        for dit in ("changé : travail/lots/01.redige.md", "changé : fiche.json", "ajouté : travail/note.md"):
            self.assertIn(dit, sortie)
        self.assertEqual(etat(self.d), apres)
        self.assertIn("pas comme avant : travail/note.md", self.reussir("annuler", "--malgre-les-changements"))
        (self.d / "travail" / "note.md").unlink()
        self.assertEqual(etat(self.d), self.avant)
        gardes = {f.name: f.read_text(encoding="utf-8") for f in SAUVEGARDES.glob("*/*/changes-depuis/**/*.*")}
        self.assertEqual(gardes["01.redige.md"], "corrigé depuis")
        self.assertIn('"numero": "4"', gardes["fiche.json"])

    def test_annuler_laisse_un_support_qui_n_est_plus_le_lien_pose(self):
        self.reussir("appliquer")
        lien = self.d / "sources" / "support" / "Été.pdf"
        (self.d.parent / "Été.pdf").unlink()
        self.assertIn("laissé, ce n'est plus le même fichier", self.reussir("annuler"))
        self.assertEqual(lien.read_text(encoding="utf-8"), "le support")  # la dernière copie
        self.assertEqual(
            {k: v for k, v in etat(self.d)["fichiers"].items() if "support/" not in k}, self.avant["fichiers"]
        )

    def test_nettoyer_deplace_et_annuler_remet(self):
        self.reussir("appliquer")
        self.assertIn("pas encore assemblé", self.reussir("nettoyer-anciens-produits"))
        self.assertTrue((self.d / "resume.md").exists())
        ecrire(self.d / "pivot.json", "{}")
        self.assertIn("rangé dans la sauvegarde : texte-redige.md", self.reussir("nettoyer-anciens-produits"))
        self.assertFalse((self.d / "texte-redige.md").exists())
        ranges = SAUVEGARDES.glob("*/*/anciens-produits/texte-redige.md")
        self.assertIn(TEXTE, [f.read_text(encoding="utf-8") for f in ranges])
        self.reussir("verifier")
        (self.d / "pivot.json").unlink()
        self.reussir("annuler")
        self.assertEqual(etat(self.d), self.avant)


class Verification(AvecAncienCours):
    def test_ce_qui_manque_se_voit(self):
        c, _ = self.d, self.reussir("appliquer")

        def sans(cle):
            fiche = self.fiche()
            fiche.pop(cle)
            ecrire_json(c / "fiche.json", fiche)

        for gate, dit in (
            (lambda: (c / "sources" / "audio.m4a").unlink(), "disparu : sources/audio.m4a"),
            (lambda: (c / "sources" / "audio.m4a").write_bytes(b"x"), "changé : sources/audio.m4a"),
            (lambda: (c / "sources" / "pages" / "1.png").unlink(), "image citée, absente : sources/pages/1.png"),
            (lambda: ecrire(c / "travail" / "segments.jsonl", ""), "changé : travail/segments.jsonl"),
            (lambda: sans("champ_inconnu"), "pas retrouvé : champ_inconnu"),
            (lambda: sans("intervenants"), "pas retrouvé : intervenant"),
            (lambda: ecrire_json(c / "exports.json", {"pdf": "oui"}), "pas retrouvé : livres"),
            (lambda: ecrire(c / "texte-redige.md", TEXTE.replace("5 mg", "50 mg")), "n'est pas celui de texte-redige"),
        ):
            with self.subTest(dit):
                gate()
                self.assertIn(dit, self.echouer("verifier"))
                self.commande("annuler", "--malgre-les-changements")
                (c / "travail" / "audio.m4a").write_bytes(b"x")
                (c / "travail" / "pages" / "1.png").write_bytes(b"x")
                self.reussir("appliquer")
                self.reussir("verifier")

    def test_un_etat_qui_recule_dans_la_liste(self):
        self.reussir("appliquer")
        (etats,) = [f for f in SAUVEGARDES.glob("*/etats-avant.json") if self.liee(f)]
        self.assertEqual(lire_json(etats), {"essai:1": "🟠"})
        ecrire_json(etats, {"essai:1": "✅"})
        self.assertIn("état dans la liste : ✅ avant, 🟠 maintenant", self.echouer("verifier"))

    def liee(self, etats):
        return Path(lire_json(self.d / "migration.json")["sauvegarde"]).parent == etats.parent

    def test_un_cours_pas_migre_ne_passe_pas(self):
        self.assertIn("pas migré", self.echouer("verifier"))

    def test_la_liste_des_processus_se_lit_vraiment(self):
        mock.patch.stopall()
        with subprocess.Popen([sys.executable, "-c", "input()", "2a-transcrire-audio.py"], stdin=subprocess.PIPE) as p:
            try:
                with self.assertRaises(SystemExit) as e:
                    travaux_en_cours.refuser_travaux_en_cours()
                self.assertIn("2a-transcrire-audio.py (processus", str(e.exception))
            finally:
                p.stdin.close()


class Choix(AvecAncienCours):
    def test_ce_que_le_registre_ne_connait_pas_est_dit_pas_migre(self):
        sauvegarde = ancien_cours(self.tmp / "UE" / "sauvegardes" / "x")
        self.inscrire(self.d, self.tmp / "disparu")
        sortie = self.reussir("appliquer")
        self.assertIn(f"le nommer pour le migrer) : {sauvegarde}", sortie)
        self.assertIn(f"introuvable : {self.tmp / 'disparu'}", sortie)
        self.assertFalse((sauvegarde / "fiche.json").exists())
        self.reussir("appliquer", sauvegarde)
        self.assertTrue((sauvegarde / "fiche.json").exists())
        self.assertIn("pas un cours", self.echouer("appliquer", self.tmp))

    def test_perimetre_de_la_seule_regle_ou_donne(self):
        ecrire_json(MAISON / "reglages.json", {"emplacements": [{"perimetre": "IFSI"}, {"perimetre": "PSE"}]})
        self.assertIn("IFSI, PSE", self.echouer("appliquer"))
        self.reussir("appliquer", "--perimetre", "PSE")
        self.assertEqual(self.fiche()["perimetre"], "PSE")
        self.reussir("annuler")
        ecrire_json(MAISON / "reglages.json", {"emplacements": [{"perimetre": "IFSI"}]})
        self.reussir("appliquer")
        self.assertEqual(self.fiche()["perimetre"], "IFSI")

    def test_un_support_introuvable_ou_en_double_est_liste(self):
        (self.d.parent / "Été.pdf").unlink()
        sortie = self.reussir("appliquer")
        self.assertIn("PAS RETROUVÉ, ou plusieurs du même nom : Été.pdf", sortie)
        self.assertIn(f"cherché dans : {self.d.parent}", sortie)
        self.assertFalse((self.d / "sources" / "support").exists())

    def test_un_support_nomme_avec_des_accents_decomposes(self):
        support = self.d.parent / "Été.pdf"
        support.rename(support.with_name(unicodedata.normalize("NFD", "Été.pdf")))
        self.reussir("appliquer")
        self.assertTrue((self.d / "sources" / "support" / "Été.pdf").exists())

    def test_un_cours_recompose_cherche_pres_de_ses_videos(self):
        compose = ancien_cours(self.tmp / "UE" / "recomposes", extraits=[{"dossier": str(self.d)}])
        (compose.parent / "Été.pdf").unlink()
        self.inscrire(compose)
        self.reussir("appliquer")
        self.assertTrue((compose / "sources" / "support" / "Été.pdf").samefile(self.d.parent / "Été.pdf"))
        self.assertEqual(lire_json(compose / "fiche.json")["extraits"], [{"dossier": str(self.d)}])
