"""Tests de la transcription : reprise, phrases, choix du modèle, relecture des passages."""

import json
import threading
from types import SimpleNamespace
from unittest import mock

import numpy as np

from banc import AvecDossier, muet, seg
from phase2a.transcription import attendre_tour_whisper, essayer_transcription, lancer_transcription
from phase2a.transcription.lire_audio_pour_whisper import HZ
from phase2a.transcription.modele_whisper import modele_du_cours
from phase2a.transcription.recouper_en_phrases import en_phrases
from phase2a.transcription.reprendre_transcription import ecrire_au_fil
from phase2b import reecouter_passages
from socle.fichiers_de_donnees import ecrire, lire_json, lire_jsonl


class FauxModele:
    """Rend un passage de 10 s par tranche d'audio ; peut tomber en panne en route."""

    def __init__(self, panne_apres=None):
        self.panne_apres = panne_apres

    def transcribe(self, audio, **_):
        def passages():
            for k in range(len(audio) // (10 * HZ)):
                if k == self.panne_apres:
                    raise RuntimeError("coupure")
                yield SimpleNamespace(start=k * 10, end=k * 10 + 10, text=f" t{int(audio[k * 10 * HZ])} ", words=None)

        return passages(), SimpleNamespace(language="fr")


class Reprise(AvecDossier):
    # La valeur du son est le numéro de sa tranche : un décalage faux se verrait.
    AUDIO = np.repeat(np.arange(12, dtype=np.float32), 10 * HZ)

    def lancer(self, d, modeles, appareil="cpu"):
        etat = lire_json(d / "travail" / "transcription.json", {"modele": "faux", "langue": None})
        with (
            mock.patch.object(lancer_transcription, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(lancer_transcription, "materiel", return_value="test"),
            mock.patch.object(lancer_transcription, "charger_modele", side_effect=modeles),
        ):
            return muet(lancer_transcription.lancer, d, etat, appareil, {})

    def verifier(self, d):
        s = lire_jsonl(d / "travail" / "segments.jsonl")
        self.assertEqual([(x["debut"], x["texte"]) for x in s], [(k * 10.0, f"t{k}") for k in range(12)])
        etat = lire_json(d / "travail" / "transcription.json")
        self.assertEqual(etat["etat"], "fini")
        self.assertRegex(etat["version_outil"], r"^\d+\.\d+\.\d+$")

    def test_reprend_apres_une_coupure_au_milieu_d_une_ligne(self):
        d = self.creer()
        with self.assertRaises(RuntimeError):
            self.lancer(d, [FauxModele(panne_apres=5)])
        fichier = d / "travail" / "segments.jsonl"
        self.assertEqual(len(lire_jsonl(fichier)), 5)
        with open(fichier, "a", encoding="utf-8", newline="\n") as f:
            f.write('{"debut": 50.0, "fin": 60')
        _, sortie = self.lancer(d, [FauxModele()])
        self.assertIn("Reprise à 00:50, 5 passages", sortie)
        self.verifier(d)

    def test_carte_graphique_en_panne_suite_sur_processeur(self):
        d = self.creer()
        _, sortie = self.lancer(d, [FauxModele(panne_apres=3), FauxModele()], "cuda")
        self.assertIn("Suite sur processeur", sortie)
        self.verifier(d)

    def test_phrases_coupees_sans_perdre_de_mot(self):
        mots = [
            SimpleNamespace(word=f" {m}", start=t, end=t + 0.9)
            for t, m in enumerate("Un deux trois quatre cinq six. Sept huit".split())
        ]
        mots += [SimpleNamespace(word=" neuf", start=20, end=21)] + [
            SimpleNamespace(word=f" m{t}", start=t, end=t + 1) for t in range(21, 60)
        ]
        r = list(en_phrases([SimpleNamespace(words=mots), SimpleNamespace(words=None, start=70, end=71, text="fin")]))
        self.assertEqual("".join(p.text for p in r), "".join(m.word for m in mots) + "fin")
        self.assertEqual([p.text.strip() for p in r[:2]], ["Un deux trois quatre cinq six.", "Sept huit"])
        self.assertTrue(all(p.end - p.start <= 26 for p in r))

    def test_l_heure_de_chaque_mot_est_gardee(self):
        mots = [
            SimpleNamespace(word=w, start=t, end=t + 1)
            for t, w in enumerate([" Aujourd", "'hui,", " on", " y", " va."])
        ]
        ecrire_au_fil(self.tmp / "s.jsonl", en_phrases([SimpleNamespace(words=mots)]), 100)
        (ligne,) = lire_jsonl(self.tmp / "s.jsonl")
        self.assertEqual(
            (ligne["texte"].split(), ligne["mots"]), (["Aujourd'hui,", "on", "y", "va."], [100, 102, 103, 104])
        )

    def test_modele_choisi_pour_le_cours(self):
        self.assertEqual(modele_du_cours(self.creer()), "large-v3-turbo")
        self.assertEqual(modele_du_cours(self.creer(id="essai:2", modele="large-v3")), "large-v3")
        with self.assertRaises(SystemExit):
            modele_du_cours(self.creer(id="essai:3", modele="grand"))

    def relire(self, d, modeles, moments, appareil="cpu", present=True):
        with (
            mock.patch.object(reecouter_passages, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(reecouter_passages, "modele_present", return_value=present),
            mock.patch.object(reecouter_passages, "charger_modele", side_effect=modeles),
        ):
            return muet(reecouter_passages.relire, d, {"modele": "large-v3"}, appareil, {}, moments)[1]

    def test_relecture_des_points_a_trancher(self):
        d = self.creer()
        ecrire(d / "travail" / "segments.jsonl", json.dumps(seg(52, 58, "d'un partus")) + "\n")
        self.assertIn("Aucun point", self.relire(d, [], []))
        ecrire(d / "travail" / "lots" / "01.md", "")
        points = [{"t": 60, "type": "doute"}, {"t": 5, "type": "ecart", "decision": "ok"}]
        ecrire(d / "travail" / "lots" / "01.corrections.jsonl", "\n".join(map(json.dumps, points)))
        sortie = self.relire(d, [RuntimeError("mémoire"), FauxModele()], [], "cuda")
        self.assertIn("Suite sur processeur", sortie)
        self.assertEqual(sortie.count("## "), 1)
        # Fenêtre de 50 à 80 s : la première tranche entendue est la 5, à 00:50.
        for present in ("## 01:00", "[00:52] d'un partus", "Relecture par large-v3 :\n[00:50] t5"):
            self.assertIn(present, sortie)
        self.assertEqual(len(lire_jsonl(d / "travail" / "segments.jsonl")), 1)

    def test_relecture_refusee_sans_modele_ou_hors_de_l_audio(self):
        d = self.creer()
        for moments, present in (([10], False), ([500], True)):
            with self.assertRaises(SystemExit):
                self.relire(d, [], moments, present=present)

    def test_essai_sur_processeur_si_la_carte_graphique_echoue(self):
        with (
            mock.patch.object(essayer_transcription, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(essayer_transcription, "materiel", side_effect=str),
            mock.patch.object(
                essayer_transcription, "charger_modele", side_effect=[RuntimeError("mémoire"), FauxModele()]
            ),
        ):
            _, sortie = muet(essayer_transcription.tester, self.creer(), {"modele": "large-v3"}, "cuda", {}, None)
        self.assertIn("Essai sur processeur", sortie)
        self.assertIn("Modèle large-v3, cpu", sortie)


class Tour(AvecDossier):
    def test_une_seule_transcription_a_la_fois(self):
        ordre, attend = [], threading.Event()

        def seconde():
            with attendre_tour_whisper.tour():
                ordre.append("seconde")

        with (
            mock.patch.object(attendre_tour_whisper, "SONDAGE", 0.01),
            mock.patch.object(attendre_tour_whisper, "print", lambda *a, **k: attend.set(), create=True),
        ):
            fil = threading.Thread(target=seconde)
            with attendre_tour_whisper.tour():
                fil.start()
                self.assertTrue(attend.wait(5), "la seconde devait attendre")
                ordre.append("première")
            fil.join(5)
        self.assertEqual(ordre, ["première", "seconde"])
