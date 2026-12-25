"""Tests du rangement d'un cours : ce que chaque phase y pose, et le refus d'un cours pas encore migré."""

import sys
from importlib import import_module
from unittest import mock

from banc import SKILL, AvecDossier, muet
from cours import registre
from dossier_du_cours.chemins_du_cours import Chemins, chemins_du_cours
from dossier_du_cours.fiche_du_cours import completer
from ecoute import avancement
from socle.fichiers import ecrire, ecrire_json, lire_json

LIGNES = """
0-suivre-cours.py completer C
0-suivre-cours.py montrer C
1-lire-documents.py C {doc}
1-recuperer-video.py audio C {doc}
1-recuperer-video.py page C
1-recuperer-video.py sous-titres C {doc}
1-recuperer-video.py nettoyer C
2-analyser-support.py remplacer C {doc}
2-analyser-support.py page C 1
2-extraire-diapos.py horodatages C
2-extraire-diapos.py titrer C
3-exporter-dossier.py C
3-repartir-cours.py apercu C
3-repartir-cours.py confirmer C
3-transcrire-audio.py tester C
3-transcrire-audio.py lancer C
3-transcrire-audio.py relire C
4-decouper-en-lots.py C
5-controler-et-assembler.py controler C
5-controler-et-assembler.py assembler C
6-ecouter-et-corriger.py ouvrir C
6-ecouter-et-corriger.py reprendre C
6-trancher-doutes.py lister C
7-creer-pdf.py C
""".strip().splitlines()


class Rangement(AvecDossier):
    def test_un_cours_neuf_a_sa_fiche_et_ses_trois_dossiers(self):
        d = self.creer(exports={"pdf": "oui"})
        noms = sorted(f.name for f in d.iterdir())
        self.assertEqual(noms, ["exports.json", "fiche.json", "images", "sources", "travail"])

    def test_des_personnes_en_texte_sont_refusees_sans_rien_creer(self):
        for faux in ("Dr Anne Martin", ["Dr Anne Martin"], [{"statut": "Dr"}], {"nom": "A"}):
            with self.subTest(faux), self.assertRaises(SystemExit) as e:
                self.creer(intervenants=faux)
            self.assertIn("une liste est attendue", str(e.exception))
        self.assertEqual(list(self.tmp.iterdir()), [])
        with self.assertRaises(SystemExit):
            completer(self.creer(), {"auteurs_support": ["A"]})


class PasMigre(AvecDossier):
    def ancien(self):
        """Le cours d'essai, tel qu'il était avant la migration."""
        d = self.creer()
        (d / "fiche.json").rename(d / "travail" / "infos.json")
        return d

    def refus(self, f, *a):
        with self.assertRaises(SystemExit) as e:
            muet(f, *a)
        return str(e.exception)

    def test_tous_les_scripts_refusent_un_ancien_dossier(self):
        d, doc = self.ancien(), self.tmp / "doc.txt"
        ecrire(doc, "x")
        # Aucun script qui prend un cours n'est oublié.
        cites = {ligne.split()[0] for ligne in LIGNES}
        tous = {f.name for f in (SKILL / "scripts").glob("*.py")}
        self.assertEqual(tous - cites, {"0-installer-environnement.py", "0-migrer-cours.py"} & tous)
        avant = sorted(d.rglob("*"))
        for ligne in LIGNES:
            script, *arguments = [str(d) if x == "C" else x.format(doc=doc) for x in ligne.split()]
            with (
                self.subTest(ligne),
                mock.patch.object(sys, "argv", [script, *arguments]),
                mock.patch.object(sys, "stdin", mock.Mock(read=lambda: "{}", isatty=lambda: False)),
            ):
                self.assertIn("ancien rangement", self.refus(import_module(script[:-3]).main))
        self.assertEqual(sorted(d.rglob("*")), avant)

    def test_une_migration_coupee_est_refusee(self):
        d = self.ancien()
        ecrire_json(d / "migration.json", {})
        self.assertIn("migration coupée", self.refus(chemins_du_cours, d))
        (d / "travail" / "infos.json").rename(d / "fiche.json")  # la fiche est là : la migration est finie
        self.assertEqual(chemins_du_cours(d).fiche, Chemins(d).fiche)

    def test_la_liste_refuse_au_lieu_de_dire_pas_fait(self):
        # « Pas fait » ferait créer un second dossier pour le même cours.
        d = self.ancien()
        videos = [{"id": "essai:1", "titre": "a"}]
        self.assertIn("ancien rangement", self.refus(registre.tableau, videos, lire_json(registre.REGISTRE)))
        self.assertIn("ancien rangement", self.refus(self.creer))
        self.assertEqual(list(self.tmp.iterdir()), [d])

    def test_la_page_d_ecoute_le_laisse_de_cote(self):
        self.ancien()
        suivis, sortie = muet(avancement.tous_les_cours)
        self.assertEqual(suivis, [])
        self.assertIn("ancien rangement", sortie)
