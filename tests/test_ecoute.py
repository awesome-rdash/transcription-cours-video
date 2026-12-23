"""Tests de l'écoute humaine : page, enregistrement, report dans les fichiers."""

import json
import threading
from http.client import HTTPConnection

from banc import SKILL, AvecTexte, muet
from cours.dossier import Cours
from cours.relecture import relecture_humaine
from ecoute.blocs import morceaux, remplacer
from ecoute.donnees import donnees
from ecoute.etat import enregistrer, lire_etat
from ecoute.report import reprendre
from ecoute.serveur import creer_serveur, ouvrir
from livraison.copie import livrer
from pdf.document import page_html
from redaction.decisions import lever
from socle.fichiers import ecrire


class Ecoute(AvecTexte):
    """Page d'écoute humaine : ce que la personne écrit arrive au bon endroit, et rien d'autre ne change."""

    REDIGE = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg.\n\n## Suite\n\n{{diapo 2}}\n"
    DOUTE = {
        "t": 30,
        "type": "doute",
        "sujet": "terme",
        "origine": "la suite",
        "recommandation": "Garder.",
        "sources": [{"titre": "HAS"}],
    }

    def setUp(self):
        super().setUp()
        self.d = self.preparer(self.REDIGE, json.dumps(self.DOUTE) + "\n", realise_par="Camille Exemple")
        (self.d / "travail" / "audio.m4a").write_bytes(bytes(range(100)))
        self.lot = self.d / "travail" / "lots" / "01.redige.md"

    def cours(self):
        return Cours(self.d)

    def lu(self):
        return self.lot.read_text(encoding="utf-8")

    def test_blocs_recolles_a_l_identique(self):
        for texte in (self.REDIGE, "{{diapo 1}}{{diapo 2}}", "avant\n{{diapo 1}}\n\n- a\n- b\n\n\n{{diapo 2}}\nfin"):
            ecrire(self.lot, texte)
            parties = morceaux(self.cours().lots[0])
            self.assertEqual("".join(parties), texte)
            for morceau in parties[::2]:
                self.assertEqual(remplacer(morceau, morceau.strip()), morceau)

    def test_la_page_montre_textes_points_et_sources(self):
        une, deux = donnees(self.cours())["diapos"]
        self.assertEqual((une["parties"], [b["texte"] for b in une["blocs"]]), (["Traitement"], ["On donne 5 mg."]))
        # Une diapo sans texte peut en recevoir.
        self.assertEqual((deux["parties"], [b["texte"] for b in deux["blocs"]]), (["Suite"], [""]))
        self.assertEqual([p["sources"] for p in deux["points"]], [[{"titre": "HAS"}]])
        self.assertEqual([p["recommandation"] for p in deux["points"]], ["Garder."])
        self.assertEqual(deux["segments"], [[30, 39, "Attention à la suite."]])

    def test_reprise_reporte_textes_reponses_et_mention(self):
        une, deux = donnees(self.cours())["diapos"]
        for action in (
            {"bloc": une["blocs"][0]["id"], "texte": "On donne 50 mg.\r\n"},
            {"bloc": deux["blocs"][0]["id"], "texte": "🗣 La suite."},
            {"point": deux["points"][0]["id"], "reponse": "confirmé"},
            {"diapo": 1, "ecoutee": True},
            {"position": 12.5},
        ):
            enregistrer(self.cours(), action)
        self.assertEqual(self.lu(), self.REDIGE)  # rien ne change avant la reprise
        self.assertEqual(donnees(self.cours())["diapos"][0]["blocs"][0]["texte"], "On donne 50 mg.")
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertEqual(
            self.lu(),
            "## Traitement\n\n{{diapo 1}}\n\nOn donne 50 mg.\n\n## Suite\n\n{{diapo 2}}\n\n🗣 La suite.\n\n",
        )
        self.assertIn("On donne [-5-] {+50+} mg.", sortie)
        self.assertEqual([x["decision"] for x in self.cours().corrections()], ["confirmé"])
        mention = relecture_humaine(self.cours().infos)
        self.assertRegex(mention, "^Relecture humaine partielle du texte rédigé, par Camille Exemple, le ")
        self.assertRegex(mention, " : 1 partie sur 2$")
        # Relancer ne refait rien.
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertIn("TEXTES MODIFIÉS : 0", sortie)
        self.assertIn("PAS REPORTÉS : 0", sortie)

    def test_un_texte_change_entre_temps_n_est_pas_ecrase(self):
        bloc = donnees(self.cours())["diapos"][0]["blocs"][0]["id"]
        enregistrer(self.cours(), {"bloc": bloc, "texte": "On donne 50 mg."})
        ecrire(self.lot, self.REDIGE.replace("5 mg", "7 mg"))
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertIn("7 mg", self.lu())
        self.assertIn("PAS REPORTÉS : 1", sortie)
        self.assertIn(bloc, lire_etat(self.cours())["blocs"])
        # Sans diapo cochée, corriger ne suffit pas pour annoncer une relecture.
        self.assertIn("Mention dans les fichiers : Pas de relecture humaine", sortie)

    def test_ni_pdf_ni_livraison_tant_que_l_ecoute_n_est_pas_reportee(self):
        une, deux = donnees(self.cours())["diapos"]
        enregistrer(self.cours(), {"point": deux["points"][0]["id"], "reponse": "confirmé"})
        for refus in (lambda: page_html(self.d), lambda: livrer(self.d, self.tmp / "final")):
            with self.assertRaises(SystemExit) as e:
                muet(refus)
            self.assertIn("reprendre", str(e.exception))
        muet(reprendre, self.cours(), None)
        page, _ = muet(page_html, self.d)
        # Répondre aux doutes n'est pas écouter le cours.
        self.assertIn("Pas de relecture humaine", page)
        livrer(self.d, self.tmp / "final")

    def test_page_des_doutes_seulement(self):
        self.assertFalse(donnees(self.cours())["doutes"])
        self.assertTrue(donnees(self.cours(), True)["doutes"])
        lever(self.cours(), {"1": "confirmé"})
        with self.assertRaises(SystemExit) as e:
            ouvrir(self.cours(), False, True)
        self.assertIn("aucun point", str(e.exception))

    def test_actions_refusees(self):
        for action in (
            {"bloc": "01:2", "texte": "{{diapo 9}}"},
            {"bloc": "01:4", "texte": "## Titre"},
            {"bloc": "01:3", "texte": "marque"},
            {"bloc": "../01:2", "texte": "a"},
            {"bloc": "09:2", "texte": "a"},
            {"diapo": 9, "ecoutee": True},
            {"autre": 1},
        ):
            with self.assertRaises(ValueError, msg=action):
                enregistrer(self.cours(), action)
        self.assertFalse((self.d / "travail" / "ecoute.json").exists())

    def test_serveur(self):
        serveur = creer_serveur(self.cours())
        fil = threading.Thread(target=serveur.serve_forever)
        fil.start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)

        def demander(chemin, methode="GET", corps=None, **entetes):
            lien = HTTPConnection("127.0.0.1", serveur.server_port, timeout=10)
            lien.request(methode, chemin, corps, {k.replace("_", "-"): v for k, v in entetes.items()})
            r = lien.getresponse()
            lu = r.read()
            lien.close()
            return r.status, lu, r.headers

        sons = bytes(range(100))
        for plage, voulu in (("bytes=10-19", sons[10:20]), ("bytes=90-", sons[90:]), ("bytes=-5", sons[-5:])):
            code, lu, entetes = demander("/audio", Range=plage)
            self.assertEqual((code, lu), (206, voulu))
        self.assertEqual(entetes["Content-Range"], "bytes 95-99/100")
        self.assertEqual(demander("/audio")[:2], (200, sons))
        self.assertEqual(demander("/audio", Range="bytes=100-")[0], 416)
        for chemin in ("/", "/ecoute.css", "/ecoute.js", "/donnees"):
            self.assertEqual(demander(chemin)[0], 200, chemin)
        for module in (SKILL / "assets" / "ecoute").glob("*.js"):
            code, lu, entetes = demander(f"/{module.name}")
            self.assertEqual((code, lu), (200, module.read_bytes()), module.name)
            self.assertEqual(entetes["Content-Type"], "text/javascript; charset=utf-8", module.name)
        for chemin in (
            "/travail/infos.json",
            "/images/../travail/infos.json",
            "/%2e%2e/x",
            "/serveur.py",
            "/../pdf/document.css",
        ):
            self.assertEqual(demander(chemin)[0], 404, chemin)
        # Un autre site ne peut ni lire ni écrire.
        self.assertEqual(demander("/donnees", Host="exemple.org")[0], 403)
        json_ = {"Content_Type": "application/json"}
        self.assertEqual(demander("/enregistrer", "POST", '{"position": 1}', Content_Type="text/plain")[0], 403)
        self.assertEqual(
            demander("/enregistrer", "POST", '{"position": 1}', Origin="http://exemple.org", **json_)[0], 403
        )
        self.assertEqual(demander("/enregistrer", "POST", "{", **json_)[0], 400)
        self.assertFalse((self.d / "travail" / "ecoute.json").exists())
        # « J'ai fini » arrête le serveur.
        self.assertEqual(demander("/enregistrer", "POST", '{"fini": true}', **json_)[0], 200)
        fil.join(10)
        self.assertFalse(fil.is_alive())

    def test_sans_audio(self):
        (self.d / "travail" / "audio.m4a").unlink()
        with self.assertRaises(SystemExit) as e:
            muet(ouvrir, self.cours(), False)
        self.assertIn("1-recuperer-video.py audio", str(e.exception))
