"""Tests de pivot.json : son format, son état, ce qui n'en sort pas, et ce qu'il garde du texte."""

import json
import re

from banc import SKILL, AvecTexte, muet
from dossier_du_cours.fiche_du_cours import completer
from phase2b.pivot.assembler_pivot import assembler, support_public
from phase2b.pivot.numeroter_parties import sans_numero
from pivot_du_cours.lire_pivot import FORMAT, lire_pivot
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.textes_par_diapo import textes_par_diapo

REDIGE = "## Traitement\n\n{{diapo 1}}\n\nOn donne **5 mg**, 2 fois.\n\n{{diapo 2}}\n\n🗣 Attention à la suite%s."
DOUTE = {"t": 30, "type": "doute", "sujet": "terme", "origine": "la suite"}
ECART = {"t": 5, "type": "ecart", "sujet": "chiffre", "origine": "5 mg"}
RELU = {"par": "Camille Exemple", "date": "2026-12-25", "ecoutees": 2, "total": 2, "unite": "diapo"}


def elements(valeur):
    """(clé, valeur) de tout le JSON, à toute profondeur."""
    if isinstance(valeur, dict):
        for cle, v in valeur.items():
            yield cle, v
            yield from elements(v)
    elif isinstance(valeur, list):
        for v in valeur:
            yield None, v
            yield from elements(v)


class AvecPivot(AvecTexte):
    def assembler(self, *points, **infos):
        """Rend le dossier du cours. Un doute ouvert a sa marque dans le texte, sinon le contrôle refuse."""
        ouvert = any(p["type"] == "doute" and not p.get("decision") for p in points)
        lignes = "".join(json.dumps(p) + "\n" for p in points)
        d = self.preparer(REDIGE % (" [⚠ à vérifier, 00:30]" if ouvert else ""), lignes, **infos)
        self.sortie = muet(assembler, Cours(d))[1]
        return d

    def complet(self):
        """Un cours qui a tout ce qu'un pivot peut porter, et tout ce qui ne doit pas en sortir."""
        logo = self.tmp / "emblème.png"
        logo.write_bytes(b"logo")
        sources = [
            {"titre": "HAS, 2023", "page": "p. 12", "lien": "https://has.fr", "apport": "**10 mg**."},
            {"titre": "Collège, 2022", "lien": "D:/chemin-prive/college.pdf"},
        ]
        extrait = {"id": "essai:v", "titre": "V", "lien": "https://exemple.fr/v", "date_video": "2026-11-03"}
        champs = "perimetre type numero organisme diplome annee_etude annee_universitaire semestre ue_numero ue_nom "
        champs += "ressource date_video date_acces realise_par partage redaction_modele redaction_effort resume_modele"
        d = self.preparer(
            REDIGE % " [⚠ à vérifier, 00:30]",
            "".join(json.dumps(p) + "\n" for p in ({**ECART, "sources": sources}, DOUTE)),
            **{c: "x" for c in champs.split()},
            intervenants=[{"nom": "Anne Martin", "statut": "Dr"}],
            auteurs_support=[{"nom": "Paul Durand"}],
            duree=39,
            lien="https://exemple.fr/page",
            fichier="D:/chemin-prive/cours.mp4",
            manques=["début coupé"],
            repartie_dans=["essai:2"],
            relecture_humaine=RELU,
            extraits=[{**extrait, "debut": 0, "fin": 39, "dossier": "D:/chemin-prive/v"}],
            logo=str(logo),
            accord="demandé",
            pdf="protégé",
            livres=["D:/chemin-prive/cours.pdf"],
            exports={"dossier": "D:/chemin-prive"},
            flux="https://exemple.fr/master.m3u8",
        )
        t = d / "travail"
        for f in (
            d / "sources" / "audio.m4a",
            d / "sources" / "video-1.mkv",
            d / "sources" / "ressource.md",
            d / "sources" / "support" / "s.pdf",
            d / "sources" / "documents" / "plan.docx",
            d / "sources" / "sous-titres-origine.vtt",
            d / "images" / "1.png",
        ):
            f.parent.mkdir(exist_ok=True)
            f.write_bytes(b"x")
        consultee = {"titre": "HAS, 2023", "origine": "liste du sujet", "points_cherches": 2, "points_trouves": 0}
        ecrire_json(t / "sources-consultees.json", [{**consultee, "ou": "D:/chemin-prive/college.pdf"}])
        champs = "version_outil date logiciel modele langue materiel appareil duree_audio calcul_s mots"
        ecrire_json(t / "transcription.json", {**dict.fromkeys(champs.split(), "x"), "mots_donnes": "x"})
        une, deux = lire_json(d / "sources" / "diapos.json")
        support = {"fichier": "s.pdf", "page": 3, "pris": "page", "image": "sources/pages/1.png"}
        ecrire_json(d / "sources" / "diapos.json", [{**une, "image": "images/1.png", "support": support}, deux])
        muet(assembler, Cours(d))
        return d


class Format(AvecPivot):
    def test_les_cles_sont_celles_du_format(self):
        ecrites = {cle for cle, _ in elements(lire_pivot(self.complet() / "pivot.json")) if cle}
        format_ = (SKILL / "references" / "formats" / "pivot-json.md").read_text(encoding="utf-8")
        self.assertEqual({c for c in ecrites if f"`{c}`" not in format_}, set(), "absentes de pivot-json.md")
        lignes = re.findall(r"^\| (`.+?) \|", format_, re.M)
        decrites = {c for ligne in lignes for c in re.findall(r"`(\w+)`", ligne)}
        self.assertEqual(decrites - ecrites, set(), "décrites, mais jamais écrites")

    def test_un_format_inconnu_ou_un_pivot_absent_est_refuse(self):
        chemin = self.assembler() / "pivot.json"
        self.assertEqual(lire_pivot(chemin)["format"], FORMAT)
        ecrire_json(chemin, {**lire_json(chemin), "format": FORMAT + 1})
        for f in (chemin, self.tmp / "absent.json"):
            with self.assertRaises(SystemExit) as e:
                lire_pivot(f)
            self.assertIn("relancer l'assemblage", str(e.exception))

    def test_rien_de_prive_ne_sort(self):
        d = self.complet()
        pivot = lire_pivot(d / "pivot.json")
        self.assertEqual([set(e) for e in pivot["cours"].pop("arborescence")], [{"dossier", "fichier"}])
        tout = list(elements(pivot))
        self.assertEqual(
            {c for c, _ in tout} & {"accord", "exports", "pdf", "livres", "logo", "flux", "dossier"}, set()
        )
        prive = re.compile(r"\b[A-Za-z]:[\\/]|^[\\/]|^file:|\.m3u8|chemin-prive")
        self.assertEqual([v for _, v in tout if isinstance(v, str) and prive.search(v)], [])
        fichiers = lire_pivot(d / "pivot.json")["fichiers"]
        self.assertEqual((d / fichiers["image_de_l_organisme"]).read_bytes(), b"logo")
        self.assertEqual((fichiers["audio"], fichiers["video"]), ("sources/audio.m4a", ["sources/video-1.mkv"]))


class Etat(AvecPivot):
    """Provisoire ou définitif, à chaque niveau de relecture."""

    def etat(self, *points, **infos):
        # Un cours neuf à chaque fois : sinon le registre rend le dossier du précédent.
        self.n = getattr(self, "n", 0) + 1
        return lire_pivot(self.assembler(*points, id=f"essai:{self.n}", **infos) / "pivot.json")["etat"]

    def test_provisoire_ou_definitif(self):
        partielle = {**RELU, "ecoutees": 1}
        cas = [
            ([], {}, []),
            ([DOUTE], {}, ["1 point à trancher"]),
            ([DOUTE, ECART], {}, ["2 points à trancher"]),
            ([{**DOUTE, "type": "ecart", "decision": "garder"}], {}, []),
            ([], {"relecture_humaine": partielle}, []),
            ([], {"relecture_modele": "aucune"}, []),
            ([], {"reecoute_a_faire": True}, ["passages douteux pas encore réécoutés"]),
        ]
        for niveau in (2, 3):
            cas += [
                ([], {"niveau": niveau}, ["écoute humaine prévue, pas faite"]),
                ([DOUTE], {"niveau": niveau}, ["1 point à trancher", "écoute humaine prévue, pas faite"]),
                ([], {"niveau": niveau, "relecture_humaine": partielle}, ["écoute humaine partielle, 1 diapo sur 2"]),
                ([], {"niveau": niveau, "relecture_humaine": RELU}, []),
            ]
        for points, infos, raisons in cas:
            with self.subTest(points=points, infos=infos):
                etat = self.etat(*points, **infos)
                self.assertEqual((etat["raisons"], etat["niveau"]), (raisons, infos.get("niveau", 1)))
                self.assertEqual(etat["version"], "provisoire" if raisons else "definitif")

    def test_une_seconde_ecoute_reportee_puis_faite(self):
        d = self.assembler()
        for a_faire, version in ((True, "provisoire"), (False, "definitif")):
            completer(d, {"reecoute_a_faire": a_faire})
            muet(assembler, Cours(d))
            self.assertEqual(lire_pivot(d / "pivot.json")["etat"]["version"], version)

    def test_des_retours_pas_reportes_rendent_provisoire(self):
        d = self.assembler()
        for retours, raisons in (
            ({"notes": {"1": "x"}}, ["retours de la page d'écoute pas reportés"]),
            ({"ecoutees": [1]}, []),
        ):
            ecrire_json(d / "travail" / "ecoute.json", retours)
            muet(assembler, Cours(d))
            self.assertEqual(lire_pivot(d / "pivot.json")["etat"]["raisons"], raisons)

    def test_sans_relecture_notee_ou_avec_une_erreur_aucun_pivot(self):
        d = self.assembler()
        fiche, lot = d / "fiche.json", d / "travail" / "lots" / "01.redige.md"
        infos, texte = lire_json(fiche), lot.read_text(encoding="utf-8")
        for change, attendu in (
            (lambda: ecrire_json(fiche, {**infos, "relecture_modele": None}), "relecture complète"),
            (lambda: lot.write_text(texte.replace("{{diapo 2}}", ""), encoding="utf-8"), "1 point(s) à corriger"),
        ):
            ecrire_json(fiche, infos)
            muet(assembler, Cours(d))
            self.assertTrue((d / "pivot.json").exists())
            change()
            with self.assertRaises(SystemExit) as e:
                muet(assembler, Cours(d))
            self.assertFalse((d / "pivot.json").exists())  # l'ancien dirait autre chose que le texte
            self.assertIn(f"pivot.json pas écrit : {attendu}", str(e.exception))


class Contenu(AvecPivot):
    def test_le_texte_se_range_sous_sa_diapo_sans_rien_perdre(self):
        redige = "avant\n\n## A\n\n## B\n\n{{diapo 1}}\n\nun\n\n## C\n\nsuite\n\n## D\n\n"
        redige += "{{diapo 2}}\n\n{{diapo 3}}\n\n## E\n"
        self.assertEqual(
            textes_par_diapo(redige),
            {1: (["A", "B"], "avant\n\nun\n\n## C\n\nsuite"), 2: (["D"], ""), 3: ([], "## E")},
        )

    def test_les_parties_sont_numerotees_une_seule_fois(self):
        redige = "## A\n\n{{diapo 1}}\n\n1. un\n\n## B\n\ndeux\n\n## C\n\n{{diapo 2}}\n\ntrois"
        d = self.preparer(redige)
        # Le résumé n'a pas la partie B, et a un titre que le texte n'a pas.
        ecrire(d / "travail" / "lots" / "01.resume.md", "## A\n\n- un\n\n## C\n\n- trois\n\n## Autre\n\n- x\n")
        pivot = self.pivot(d)
        une, deux = pivot["diapos"]
        self.assertEqual((une["parties"], une["texte"]), (["1. A"], "1. un\n\n## 2. B\n\ndeux"))
        self.assertEqual(deux["parties"], ["3. C"])
        self.assertEqual(re.findall("## .+", pivot["resume"]), ["## 1. A", "## 3. C", "## Autre"])
        self.assertEqual(sans_numero(une["texte"]), "1. un\n\n## B\n\ndeux")

    def test_une_page_est_sure_par_son_image_ou_sa_ressemblance(self):
        for support, sure in (
            ({"pris": "page", "note": 0.4}, True),
            ({"pris": "capture", "note": 0.9}, True),
            ({"pris": "capture", "note": 0.89}, False),
            ({"pris": "capture"}, False),
        ):
            self.assertEqual(support_public({"fichier": "s.pdf", "page": 3, **support})["page_sure"], sure, support)
        self.assertIsNone(support_public(None))

    def test_un_point_est_a_sa_diapo_avec_son_etat(self):
        source = {"titre": "HAS, 2023", "apport": "**10 mg**."}
        points = [
            {**ECART, "recommandation": "Suivre la diapo.", "sources": [source]},
            {**ECART, "t": 26, "decision": "garder l'oral"},
            {**DOUTE, "t": 27, "type": "ecart", "decision": "Doute maintenu : inaudible"},
            {"t": 28, "type": "correction", "origine": "a", "correction": "b"},
        ]
        d = self.preparer(
            REDIGE % ".\n\n**Écart** : mal entendu : **la suite**.\nDoute maintenu : inaudible",
            "".join(json.dumps(p) + "\n" for p in points),
            relecture_humaine=RELU,
        )
        muet(assembler, Cours(d))
        pivot = lire_pivot(d / "pivot.json")
        une, deux = pivot["diapos"]
        self.assertEqual(
            [(p["etat"], p["entendu"], p["sources"]) for p in une["points"]], [("ouvert", "5 mg", [source])]
        )
        self.assertEqual(une["points"][0]["recommandation"], "Suivre la diapo.")
        self.assertEqual([p["etat"] for p in deux["points"]], ["tranché", "maintenu"])
        self.assertEqual(deux["paroles"], [[30, 39, "Attention à la suite."]])
        self.assertEqual([c["t"] for c in pivot["corrections"]], [5, 26, 27, 28])
        self.assertEqual(
            (pivot["etat"]["points_ouverts"], pivot["profil"], une["parties"]), (1, "cours-ifsi", ["1. Traitement"])
        )
