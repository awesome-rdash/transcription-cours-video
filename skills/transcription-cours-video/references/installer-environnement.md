# Installer l'environnement

À suivre quand `0-installer-environnement.py verifier` ne répond pas `"pret": true`, ou signale une carte NVIDIA sans ses bibliothèques.

- `"pret"` n'est pas `true` : dire ce qui sera installé (environnement Python dans `~/.transcription-cours-video/`, environ 500 Mo, puis au premier usage un modèle d'environ 1,6 Go, ou 3,1 Go pour `large-v3`), **attendre l'accord**, puis `0-installer-environnement.py installer`.
- Carte NVIDIA présente sans `bibliotheques_nvidia` : proposer `installer --nvidia` (plus de 1 Go). Facultatif, le processeur suffit ; à l'essai, une MX450 de 2 Go allait 3,5 fois plus vite. Une fois installé, comparer avec `2a-transcrire-audio.py tester --appareil cpu` puis `cuda`, et garder le plus rapide dans les réglages.
