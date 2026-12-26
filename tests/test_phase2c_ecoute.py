"""Tests de l'écoute humaine : page, enregistrement, report dans les fichiers."""

import json
import os
import socket
import threading
import unittest
from http.client import HTTPConnection
from unittest import mock

from banc import SKILL, AvecTexte, muet
from dossier_du_cours.fiche_du_cours import completer
from mise_en_forme.mention_relecture_humaine import relecture_humaine
from phase2b.pivot.assembler_pivot import assembler
from phase2c.ecoute import avancement_des_ecoutes, page_accueil_ecoutes, poser_raccourci_bureau
from phase2c.ecoute.deplacer_paragraphe import coller, detacher
from phase2c.ecoute.donnees_page_ecoute import donnees
from phase2c.ecoute.etat_ecoute_json import enregistrer, lire_etat
from phase2c.ecoute.reporter_retours_ecoute import reprendre
from phase2c.ecoute.serveur_page_ecoute import creer_serveur, ouvrir
from phase2c.noter_decisions import lever
from socle.fichiers_de_donnees import ecrire, lire_json
from texte_de_travail.blocs_modifiables import morceaux, remplacer
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.decouper_en_paragraphes import paragraphes


class AvecCours(AvecTexte):
    """Un cours rédigé, avec un doute et son audio."""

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
        (self.d / "sources" / "audio.m4a").write_bytes(bytes(range(100)))
        self.lot = self.d / "travail" / "lots" / "01.redige.md"

    def marquer_le_doute(self):
        """Un doute ouvert sans sa marque dans le texte ne s'assemble pas."""
        ecrire(self.lot, self.REDIGE + "\nLa suite [⚠ à vérifier, 00:30].\n")

    def cours(self):
        return Cours(self.d)


class Ecoute(AvecCours):
    """Page d'écoute humaine : ce que la personne écrit arrive au bon endroit, et rien d'autre ne change."""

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

    def test_paragraphes(self):
        for texte, voulu in (
            ("", []),
            ("Un. Deux.\nSuite.\n\nTrois.", ["Un. Deux.\nSuite.", "Trois."]),
            ("Il impose :\n- a\n    - b\n\n    - c\n- d", ["Il impose :", "- a\n    - b\n\n    - c", "- d"]),
            ("1. a\n2. b\n\n3. c\n\nFin.", ["1. a\n2. b\n\n3. c", "Fin."]),
            (
                "**Question** : a ?\n**Réponse** : b.\n\n\n| a |\n|---|",
                ["**Question** : a ?\n**Réponse** : b.", "| a |\n|---|"],
            ),
        ):
            trouves = paragraphes(texte)
            self.assertEqual([p for _, p in trouves], voulu, texte)
            self.assertEqual("".join(s + p for s, p in trouves), texte)
        self.assertEqual(detacher("- a\n- b", premier=True), ("- b", "- a"))
        self.assertEqual(coller("- a", "- b"), "- a\n- b")
        self.assertEqual(coller("Un.", "- b"), "Un.\n\n- b")

    def preparer_deplacement(self):
        ecrire(self.lot, "{{diapo 1}}\n\nUn.\n\nDeux.\n\n{{diapo 2}}\n\nTrois.\n\nQuatre.\n")
        return [d["blocs"][-1]["id"] for d in donnees(self.cours())["diapos"]]

    def textes(self):
        return [d["blocs"][-1]["texte"] for d in donnees(self.cours())["diapos"]]

    def deplacer(self, de, vers, passage):
        return enregistrer(self.cours(), {"deplacer": de, "vers": vers, "passage": passage})

    def test_deplacer_puis_reprendre(self):
        une, deux = self.preparer_deplacement()
        recu = self.deplacer(deux, une, "Trois.")
        self.assertEqual({b["id"]: b["lies"] for b in recu["blocs"]}, {une: [deux], deux: [une]})
        self.assertEqual(self.textes(), ["Un.\n\nDeux.\n\nTrois.", "Quatre."])
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertEqual(self.lu(), "{{diapo 1}}\n\nUn.\n\nDeux.\n\nTrois.\n\n{{diapo 2}}\n\nQuatre.\n")
        self.assertIn("PASSAGES DÉPLACÉS : 1", sortie)
        self.assertIn(f"de la diapo 2 (bloc {deux}) à la diapo 1 (bloc {une})\nTrois.", sortie)
        self.assertEqual(lire_etat(self.cours())["deplacements"], [])

    def test_seul_le_bord_se_deplace_et_l_ordre_est_garde(self):
        une, deux = self.preparer_deplacement()
        for passage in ("Quatre.", "autre"):
            with self.assertRaises(ValueError):
                self.deplacer(deux, une, passage)
        self.deplacer(deux, une, "Trois.")
        self.deplacer(deux, une, "Quatre.")
        self.assertEqual(self.textes(), ["Un.\n\nDeux.\n\nTrois.\n\nQuatre.", ""])
        with self.assertRaises(ValueError):
            self.deplacer(deux, une, "")
        # Renvoyés par l'autre bouton : le texte d'avant, et plus rien à suivre.
        self.deplacer(une, deux, "Quatre.")
        self.deplacer(une, deux, "Trois.")
        etat = lire_etat(self.cours())
        self.assertEqual((etat["blocs"], etat["deplacements"]), ({}, []))

    def test_annuler_un_deplacement_des_deux_cotes(self):
        une, deux = self.preparer_deplacement()
        avant = self.textes()
        for bloc in (une, deux):
            self.deplacer(une, deux, "Deux.")
            self.assertEqual(self.textes(), ["Un.", "Deux.\n\nTrois.\n\nQuatre."])
            recu = enregistrer(self.cours(), {"annuler": bloc})
            self.assertEqual({b["id"] for b in recu["blocs"]}, {une, deux})
            self.assertEqual(self.textes(), avant)

    def test_un_deplacement_se_reporte_en_entier_ou_pas_du_tout(self):
        une, deux = self.preparer_deplacement()
        self.deplacer(deux, une, "Trois.")
        change = self.lu().replace("Un.", "Zéro.")
        ecrire(self.lot, change)
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertEqual(self.lu(), change)
        self.assertIn("PASSAGES DÉPLACÉS : 0", sortie)
        self.assertIn("PAS REPORTÉS : 2", sortie)
        self.assertEqual(len(lire_etat(self.cours())["deplacements"]), 1)

    def test_note_pour_claude(self):
        self.marquer_le_doute()
        enregistrer(self.cours(), {"note": 2, "texte": " Ajouter : voir le TD 3.\r\n"})
        self.assertEqual([d["note"] for d in donnees(self.cours())["diapos"]], ["", "Ajouter : voir le TD 3."])
        self.assertEqual(self.pivot(self.d)["etat"]["raisons"][1:], ["retours de la page d'écoute pas reportés"])
        _, sortie = muet(reprendre, self.cours(), None)
        self.assertIn("NOTES POUR CLAUDE : 1\n\n[00:25] diapo 2\nAjouter : voir le TD 3.", sortie)
        self.assertIn("voir le TD 3", (self.d / "travail" / "retours.md").read_text(encoding="utf-8"))
        self.assertEqual(lire_etat(self.cours())["notes"], {})
        enregistrer(self.cours(), {"note": 1, "texte": "a"})
        enregistrer(self.cours(), {"note": 1, "texte": " "})
        self.assertEqual(lire_etat(self.cours())["notes"], {})

    def test_provisoire_tant_que_l_ecoute_n_est_pas_reportee(self):
        self.marquer_le_doute()
        une, deux = donnees(self.cours())["diapos"]
        enregistrer(self.cours(), {"point": deux["points"][0]["id"], "reponse": "confirmé"})
        self.assertIn("retours de la page d&#x27;écoute pas reportés", self.page(self.d))
        muet(reprendre, self.cours(), None)
        ecrire(self.lot, self.REDIGE)
        page = self.page(self.d)
        # Répondre aux doutes n'est pas écouter le cours.
        self.assertIn("Pas de relecture humaine", page)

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
            {"deplacer": "01:4", "vers": "01:4", "passage": "On donne 5 mg."},
            {"deplacer": "01:4", "vers": "09:2", "passage": "On donne 5 mg."},
            {"deplacer": "01:8", "vers": "01:4", "passage": ""},
            {"note": 9, "texte": "a"},
            {"annuler": "09:2"},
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
        with mock.patch("pathlib.Path.read_bytes", side_effect=OSError("skill mis à jour")):
            self.assertEqual(demander("/champ-de-correction.js")[0], 200)  # la page lancée garde sa version entière
        for chemin in ("/", "/page-ecoute.css", "/page-ecoute.js", "/donnees"):
            self.assertEqual(demander(chemin)[0], 200, chemin)
        modules = list((SKILL / "assets" / "2c-ecoute").glob("*.js"))
        self.assertTrue(modules)
        for module in modules:
            code, lu, entetes = demander(f"/{module.name}")
            self.assertEqual((code, lu), (200, module.read_bytes()), module.name)
            self.assertEqual(entetes["Content-Type"], "text/javascript; charset=utf-8", module.name)
        for chemin in (
            "/fiche.json",
            "/images/../fiche.json",
            "/%2e%2e/x",
            "/serveur.py",
            "/../3-pdf/mise-en-page.css",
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

    def test_ouvrir_tout_le_cours_en_prevoit_l_ecoute(self):
        def niveau():
            return self.cours().infos["niveau"]

        with mock.patch("phase2c.ecoute.serveur_page_ecoute.Serveur.serve_forever"):
            muet(ouvrir, self.cours(), False, True)  # les seuls points à trancher
            self.assertEqual(niveau(), 1)
            _, sortie = muet(ouvrir, self.cours(), False)
            self.assertIn("passe au niveau 2", sortie)
            self.assertEqual(niveau(), 2)
            completer(self.d, {"niveau": 3})
            self.assertNotIn("niveau", muet(ouvrir, self.cours(), False)[1])
            self.assertEqual(niveau(), 3)

    def test_sans_audio(self):
        (self.d / "sources" / "audio.m4a").unlink()
        with self.assertRaises(SystemExit) as e:
            muet(ouvrir, self.cours(), False)
        self.assertIn("récupérer l'audio", str(e.exception))
        self.assertEqual(self.cours().infos["niveau"], 1)  # rien ne s'est ouvert


class Accueil(AvecCours):
    """La liste des cours, qui vit sans Claude."""

    def setUp(self):
        super().setUp()
        self.marquer_le_doute()
        muet(assembler, self.cours())
        self.ident = avancement_des_ecoutes.repere(self.d)

    def ouvrir_accueil(self):
        serveur = page_accueil_ecoutes.creer_accueil(0)
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        return serveur

    def demander(self, serveur, chemin, corps=None):
        lien = HTTPConnection("127.0.0.1", serveur.server_port, timeout=10)
        entetes = {"Content-Type": "application/json"} if corps else {}
        lien.request("POST" if corps else "GET", chemin, corps and json.dumps(corps), entetes)
        r = lien.getresponse()
        lu = r.read()
        lien.close()
        return r.status, lu

    def statut(self):
        return avancement_des_ecoutes.tous_les_cours()[0]["statut"]

    def test_un_cours_s_ouvre_seul_et_reprend_ou_il_en_etait(self):
        serveur = self.ouvrir_accueil()
        for chemin in ("/", "/lister-cours-a-ecouter.js", "/page-accueil.css", "/elements-de-page.js"):
            self.assertEqual(self.demander(serveur, chemin)[0], 200, chemin)
        liste = json.loads(self.demander(serveur, "/liste")[1])
        self.assertEqual([(x["id"], x["statut"], x["points"]) for x in liste], [(self.ident, "a_ecouter", 1)])
        page = f"/cours/{self.ident}/"
        for reste in ("", "page-ecoute.js", "audio"):
            self.assertEqual(self.demander(serveur, page + reste)[0], 200, reste)
        donnees_ = json.loads(self.demander(serveur, page + "donnees")[1])
        self.assertFalse(donnees_["doutes"])
        self.assertTrue(json.loads(self.demander(serveur, f"/points/{self.ident}/donnees")[1])["doutes"])
        self.assertEqual(self.cours().infos["niveau"], 1)  # la liste montre tous les cours, elle n'en prévoit aucun
        self.assertEqual(self.demander(serveur, page + "enregistrer", {"diapo": 1, "ecoutee": True})[0], 200)
        self.assertEqual(self.statut(), "en_cours")
        self.assertEqual(self.demander(serveur, page + "enregistrer", {"fini": True})[0], 200)
        # Le cours est fini, la liste reste ouverte.
        self.assertEqual(json.loads(self.demander(serveur, "/liste")[1])[0]["statut"], "a_reprendre")
        self.assertTrue(json.loads(self.demander(serveur, page + "donnees")[1])["diapos"][0]["ecoutee"])
        for chemin in (
            "/cours/inconnu/",
            f"/cours/{self.ident}",
            "/cours/../x",
            f"{page}fiche.json",
            "/donnees",
        ):
            self.assertEqual(self.demander(serveur, chemin)[0], 404, chemin)
        self.assertEqual(self.demander(serveur, "/cours/inconnu/enregistrer", {"fini": True})[0], 400)

    def test_seuls_les_cours_prets_sont_montres(self):
        for fichier in ("pivot.json", "sources/audio.m4a"):
            garde = (self.d / fichier).read_bytes()
            (self.d / fichier).unlink()
            self.assertEqual(avancement_des_ecoutes.tous_les_cours(), [], fichier)
            (self.d / fichier).write_bytes(garde)
        # Un cours illisible ne cache pas les autres.
        ecrire(self.lot, self.REDIGE)
        autre = self.tmp / "casse"
        ecrire(autre / "fiche.json", "{")
        registre = lire_json(avancement_des_ecoutes.REGISTRE)
        ecrire(avancement_des_ecoutes.REGISTRE, json.dumps({**registre, "x": {"dossier": str(autre)}}))
        suivis, sortie = muet(avancement_des_ecoutes.tous_les_cours)
        self.assertEqual(len(suivis), 1)
        self.assertIn("laissé de côté", sortie)

    def test_statuts_jusqu_a_la_reprise_meme_coupee(self):
        pivot = self.d / "pivot.json"
        enregistrer(self.cours(), {"diapo": 1, "ecoutee": True})
        self.assertEqual(self.statut(), "en_cours")
        enregistrer(self.cours(), {"fini": True})
        self.assertEqual(self.statut(), "a_reprendre")
        self.assertIn("FINIS, À REPRENDRE : 1", muet(avancement_des_ecoutes.afficher)[1])
        os.utime(pivot, (1, 1))  # texte assemblé avant la reprise
        muet(reprendre, self.cours(), None)
        # Reporté, pas encore intégré : une session coupée ici doit pouvoir le retrouver.
        self.assertEqual(self.statut(), "a_reprendre")
        self.assertIn("RÉPONSES NOTÉES : 0", (self.d / "travail" / "retours.md").read_text(encoding="utf-8"))
        muet(assembler, self.cours())
        self.assertEqual(self.statut(), "fait")
        # Rouvrir sans rien changer ne remet pas le cours en jeu ; y corriger quelque chose, si.
        enregistrer(self.cours(), {"position": 3})
        self.assertEqual(self.statut(), "fait")
        enregistrer(self.cours(), {"diapo": 2, "ecoutee": True})
        self.assertEqual(self.statut(), "en_cours")

    def test_deuxieme_lancement_et_port_pris(self):
        serveur = self.ouvrir_accueil()
        _, sortie = muet(page_accueil_ecoutes.accueillir, False, serveur.server_port)
        self.assertIn("déjà lancée", sortie)
        with socket.socket() as autre:
            autre.bind(("127.0.0.1", 0))
            autre.listen()
            with (
                mock.patch.object(page_accueil_ecoutes, "deja_lance", return_value=False),
                self.assertRaises(SystemExit) as e,
            ):
                page_accueil_ecoutes.accueillir(False, autre.getsockname()[1])
        self.assertIn("autre programme", str(e.exception))

    @unittest.skipUnless(os.name == "nt", "Windows seulement")
    def test_raccourci(self):
        _, sortie = muet(poser_raccourci_bureau.poser, str(self.tmp))
        self.assertTrue((self.tmp / poser_raccourci_bureau.NOM).exists(), sortie)
