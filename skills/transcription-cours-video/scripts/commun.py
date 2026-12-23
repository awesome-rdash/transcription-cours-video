"""Renvoi provisoire vers socle/ et cours/, le temps de la refonte. À supprimer : importer depuis ces dossiers."""

from cours.dossier import fiche_du_cours  # noqa: F401
from cours.verrous import refuser_ecoute_en_attente, refuser_sans_relecture  # noqa: F401
from socle.chemins import MAISON, SKILL  # noqa: F401
from socle.console import erreur  # noqa: F401
from socle.fichiers import ecrire, ecrire_json, lire_json, lire_jsonl  # noqa: F401
from socle.materiel import carte_nvidia  # noqa: F401
from socle.noms import slug  # noqa: F401
from socle.temps import MOIS, date_fr, hms  # noqa: F401
