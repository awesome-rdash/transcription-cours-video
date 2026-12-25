# Ajouter un script ou une commande

Une commande de plus dans un script existant vaut mieux qu'un nouveau script, tant qu'elle sert la même étape et le même objet.

1. La logique : un fichier dans le dossier de sa phase (`<skill>/scripts/phaseN/<dossier>/`), d'après `conception/architecture.md`. Fonctions sans `print` ni `argparse` quand c'est possible : elles se testent seules.
2. Le point d'entrée `<skill>/scripts/N-verbe-objet.py` : docstring d'aide, arguments, appel. Forme de la docstring : voir « Point d'entrée » dans `conception/architecture.md`.
3. Un fichier écrit passe par `socle/fichiers_de_donnees.py` (`ecrire`, `ecrire_json`) : écriture entière ou pas du tout, fins de ligne LF.
4. Une erreur attendue passe par `erreur()` de `socle/console_du_script.py`, avec ce qu'il faut faire ensuite.
5. Le citer : dans `<skill>/etapes/N-….md`, dans le tableau de `<skill>/SKILL.md`, dans `ETAPES` (`scripts/phase3/pdf/etapes_du_skill.py`) ou `docs/textes.py`.
6. Un test dans le fichier de ce dossier, `tests/test_phaseN_<dossier>.py`.
7. `docs/generer.py`, pour l'aide du script.
