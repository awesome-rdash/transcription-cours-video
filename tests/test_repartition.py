"""Tests de la répartition : ce que contient une vidéo, et les cours recomposés à partir d'extraits."""

import json

from banc import AvecDossier, muet, seg
from cours import creation, registre
from cours.dossier import Cours
from cours.fiche_technique import ecrire_fiche
from ecoute import avancement
from redaction.lots import ecrire_lots
from repartition.apercu import apercu
from repartition.composition import composer, montrer_coupures
from repartition.confirmation import confirmer
from repartition.recalage import garder, recaler_diapos
from socle.fichiers import ecrire, ecrire_json, lire_json


def ecrire_son(fichier, secondes, hz):
    """Un son dont la hauteur ne compte pas : seule sa durée est vérifiée."""
    import av
    import numpy as np

    with av.open(str(fichier), "w") as s:
        piste = s.add_stream("aac", rate=hz, layout="stereo")
        onde = np.sin(np.arange(secondes * hz) * 0.05).astype(np.float32) * 0.2
        trame = av.AudioFrame.from_ndarray(np.stack([onde, onde]), format="fltp", layout="stereo")
        trame.sample_rate, trame.pts = hz, 0
        s.mux(piste.encode(trame))
        s.mux(piste.encode(None))


def duree_du_son(fichier):
    import av

    with av.open(str(fichier)) as e:
        return sum(t.samples / t.sample_rate for t in e.decode(audio=0))


class Recalage(AvecDossier):
    def test_chaque_passage_va_d_un_seul_cote_de_la_coupure(self):
        segments = [seg(i, i + 1.5, f"m{i}") for i in range(60)]
        for coupure in (20, 20.75, 21.2):
            self.assertEqual(garder(segments, 0, coupure) + garder(segments, coupure, 100), segments)

    def test_diapo_deja_affichee_gardee_seulement_si_on_en_parle(self):
        d = [{"debut": t, "titre": nom} for t, nom in ((0, "A"), (50.8, "B"), (90, "C"))]

        def titres(segments, debut):
            return [(x["debut"], x["titre"]) for x in recaler_diapos(d, segments, debut, 100, 5)]

        self.assertEqual(titres([seg(62, 70)], 60), [(5, "B"), (35, "C")])
        self.assertEqual(titres([seg(30, 39), seg(41, 49)], 40), [(5, "A"), (15.8, "B"), (55, "C")])
        # Rien n'est dit entre la coupure et B : A est la dernière diapo de l'autre cours.
        self.assertEqual(titres([seg(30, 39), seg(51, 60)], 40), [(5, "B"), (55, "C")])
        # Au début d'une vidéo, une diapo de titre sans parole reste.
        self.assertEqual(titres([seg(60, 70)], 0)[0], (5, "A"))


class Repartition(AvecDossier):
    def video(self, nom, hz=44100, diapos=True, **infos):
        """20 s, un passage de 2 s toutes les 2 s, une diapo toutes les 10 s."""
        from PIL import Image

        d = self.creer(titre=nom, id=f"essai:{nom}", lien=f"https://exemple.fr/{nom}", **infos)
        t = d / "travail"
        passages = [seg(i, i + 2, f"{nom}{i}") for i in range(0, 20, 2)]
        ecrire(t / "segments.jsonl", "".join(json.dumps(s) + "\n" for s in passages))
        ecrire_json(t / "transcription.json", {"etat": "fini", "modele": "faux", "duree_audio": 20, "calcul_s": 5})
        ecrire_son(t / "audio.m4a", 20, hz)
        if diapos:
            fiches = [{"n": n, "debut": 10 * n - 10, "titre": f"{nom} {n}", "image": f"images/{n}.png"} for n in (1, 2)]
            for f in fiches:
                Image.new("RGB", (64, 36), "red").save(d / f["image"])
            ecrire_json(t / "diapos.json", fiches)
        return d

    def composer(self, *extraits, titre="Réel", **infos):
        demandes = [{"cours": str(c), "debut": debut, "fin": fin} for c, debut, fin in extraits]
        return muet(composer, self.tmp, {"titre": titre, "extraits": demandes, **infos})[0]

    def refus(self, f, *a, **k):
        with self.assertRaises(SystemExit) as e:
            muet(f, *a, **k)
        return str(e.exception)

    def test_un_cours_a_cheval_sur_deux_videos(self):
        a = self.video("a", ue_numero="2.1", numero="7", intervenant="Autre", partage="promotion", modele="large-v3")
        b = self.video("b", hz=48000, partage="usage personnel")
        avant = {f: f.read_bytes() for v in (a, b) for f in v.rglob("*") if f.is_file() and f.name != "infos.json"}
        d, extraits = self.composer((a, "00:10", None), (b, 0, 10), numero="8")
        c = Cours(d)
        # Tout ce qui est dans les extraits, une seule fois, sur une seule ligne de temps.
        self.assertEqual(
            [s["texte"] for s in c.segments], [f"a{i}" for i in range(10, 20, 2)] + ["b0", "b2", "b4"] + ["b6", "b8"]
        )
        for i, s in enumerate(c.segments):
            self.assertAlmostEqual(s["debut"], 2 * i, delta=0.1)
        self.assertEqual([(x["n"], x["titre"]) for x in c.diapos], [(1, "a 2"), (2, "b 1")])
        self.assertTrue(all((d / x["image"]).is_file() for x in c.diapos))
        self.assertAlmostEqual(duree_du_son(d / "travail" / "audio.m4a"), 20, delta=0.2)
        self.assertEqual(c.infos["duree"], 20)
        # Ce qui décrit la vidéo est repris, pas ce qui peut être celui d'un autre cours.
        self.assertEqual((c.infos["ue_numero"], c.infos["numero"], c.infos["modele"]), ("2.1", "8", "large-v3"))
        self.assertNotIn("intervenant", c.infos)
        self.assertEqual(c.infos["partage"], "promotion ; usage personnel")
        # Sa fiche dit d'où il vient, sans chemin de la machine.
        fiche = lire_json(d / "fiche-technique.json")
        self.assertEqual([(e["id"], e["debut"]) for e in fiche["cours"]["extraits"]], [("essai:a", 10), ("essai:b", 0)])
        self.assertNotIn(str(self.tmp.resolve()), str(fiche).replace("\\\\", "\\"))
        self.assertEqual(fiche["transcription"]["duree_audio"], 20)
        # Les vidéos d'origine ne changent pas.
        self.assertEqual({f: f.read_bytes() for f in avant}, avant)
        # La suite l'accepte, et le document dit d'où il vient.
        muet(ecrire_lots, c, 1800)
        brute = (d / "transcription-brute.md").read_text(encoding="utf-8")
        self.assertIn(
            "**Vidéos d'origine** : [a](https://exemple.fr/a), de 00:10 à 00:20, ici à partir de 00:00 ;", brute
        )
        self.assertIn("a18", muet(montrer_coupures, extraits)[1])

    def test_relancer_corrige_la_coupure_dans_le_meme_dossier(self):
        a, b = self.video("a"), self.video("b")
        ecrire_fiche(b)
        d, _ = self.composer((a, 0, None), (b, 0, 10))
        self.assertEqual(lire_json(b / "fiche-technique.json")["cours"]["repartie_dans"], [Cours(d).infos["id"]])
        d2, _ = self.composer((a, 0, 10))
        self.assertEqual(d2, d)
        self.assertEqual(len(Cours(d).segments), 5)
        self.assertEqual(len(list((d / "images").glob("*.png"))), 1)
        # b n'y est plus : elle redevient une vidéo à part entière.
        self.assertEqual(lire_json(b / "travail" / "infos.json")["repartie_dans"], [])
        self.assertNotIn("repartie_dans", lire_json(b / "fiche-technique.json")["cours"])
        ecrire(d / "travail" / "lots" / "01.redige.md", "x")
        self.assertIn("a commencé", self.refus(self.composer, (a, 0, None)))
        self.assertEqual(len(Cours(d).segments), 5)

    def test_extrait_sans_diapo(self):
        a, b = self.video("a", diapos=False), self.video("b")
        d, _ = self.composer((a, 0, None), (b, 0, None), titre="Mixte")
        self.assertEqual(
            [(x["titre"], x["image"] is None) for x in Cours(d).diapos],
            [("Partie 1", True), ("b 1", False), ("b 2", False)],
        )
        self.assertEqual([len(s) for _, s in Cours(d).parties], [10, 5, 5])
        d, _ = self.composer((a, 0, None), titre="Sans")
        self.assertFalse((d / "travail" / "diapos.json").exists())

    def test_demandes_refusees_sans_rien_creer(self):
        a = self.video("a")
        for debut, fin in ((10, 5), (0, 60), (25, None), (-1, 5)):
            self.assertIn("extrait impossible", self.refus(self.composer, (a, debut, fin)))
        self.assertIn("titre", self.refus(composer, self.tmp, {"extraits": []}))
        d, _ = self.composer((a, 0, 10))
        self.assertIn("déjà un cours recomposé", self.refus(self.composer, (d, 0, None), titre="Autre"))
        ecrire_json(a / "travail" / "transcription.json", {"etat": "en cours"})
        self.assertIn("pas transcrite", self.refus(self.composer, (a, 0, None), titre="Autre"))
        self.assertEqual([x.name for x in (self.tmp / "cours-recomposes").iterdir()], ["reel"])

    def test_pas_de_redaction_sans_contenu_verifie(self):
        a = self.video("a")
        self.assertIn("pas vérifié", self.refus(ecrire_lots, Cours(a), 1800))
        self.assertEqual(confirmer([a]), 1)
        muet(ecrire_lots, Cours(a), 1800)
        self.composer((a, 0, 10))
        self.assertIn("vidéo répartie", self.refus(ecrire_lots, Cours(a), 1800))
        self.assertIn("déjà répartie", self.refus(confirmer, [a]))

    def test_confirmer_tout_ou_rien(self):
        a, b = self.video("a"), self.video("b")
        ecrire_json(b / "travail" / "transcription.json", {"etat": "en cours"})
        self.refus(confirmer, [a, b])
        self.assertNotIn("contenu_verifie", lire_json(a / "travail" / "infos.json"))

    def test_une_video_repartie_est_faite_quand_ses_cours_le_sont(self):
        a = self.video("a")
        un, deux = self.composer((a, 0, 10), titre="Un")[0], self.composer((a, 10, None), titre="Deux")[0]

        def ligne():
            videos = [{"id": "essai:a", "titre": "a"}]
            return registre.tableau(videos, lire_json(registre.REGISTRE, {})).splitlines()[2]

        self.assertIn("| 🟠 | 1 | a → cours réels : Un, Deux |", ligne())
        for d, etat in ((un, "🟠"), (deux, "✅")):
            for f in registre.FICHIERS:
                ecrire(d / f, "x")
            self.assertIn(f"| {etat} |", ligne())

    def test_la_page_d_ecoute_montre_le_cours_et_jamais_les_videos(self):
        a = self.video("a")
        d, _ = self.composer((a, 0, None), relecture_modele="Opus")
        ecrire(d / "texte-redige.md", "x")
        self.assertEqual([x["titre"] for x in avancement.tous_les_cours()], ["Réel"])

    def test_apercu(self):
        a = self.video("a", date_video="2026-01-02")
        lignes = apercu(a).splitlines()
        self.assertIn("2026-01-02 · 00:20 · transcrite · contenu à vérifier", lignes[2])
        self.assertEqual(lignes[3], "00:00 | a 1 / a 2 | « a0 »")
        self.assertIn("dernière phrase | « a18 »", lignes[-1])

    def test_apercu_sans_transcription_ni_diapos_extraites(self):
        d = creation.creer(self.tmp, {"titre": "V", "id": "essai:v", "duree": 700})[0]
        ecrire_json(d / "travail" / "horodatages.json", {"diapos": [{"t": 310, "titre": "", "texte": "Les\nlipides"}]})
        sortie = apercu(d)
        self.assertIn("PAS TRANSCRITE", sortie)
        self.assertIn("05:00 | Les lipides", sortie)
