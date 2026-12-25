"""Test de la suppression de la vidéo, à la demande de la personne."""

from banc import AvecDossier
from phase1.recuperation.supprimer_video import nettoyer


class Suppression(AvecDossier):
    def test_la_video_part_l_audio_reste(self):
        d = self.creer()
        for n in ("audio.m4a", "video.mkv", "segments.jsonl"):
            (d / "travail" / n).write_text("x", encoding="utf-8")
        self.assertEqual(nettoyer(d), ["video.mkv"])
        for n in ("audio.m4a", "segments.jsonl"):
            self.assertTrue((d / "travail" / n).exists(), n)
