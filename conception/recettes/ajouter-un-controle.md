# Ajouter un contrôle du texte rédigé

Un contrôle est ce que la machine peut vérifier seule sur un `NN.redige.md`. Il ne remplace pas la relecture complète.

1. `<skill>/scripts/phase2b/controles/controler_<sujet>.py` : une fonction `controler_<sujet>(…)` qui rend une liste de messages, vide si tout va bien.
2. L'inscrire dans `controler_lots_rediges.py`, à côté, sous « À CORRIGER » (faute certaine, bloque) ou « À REGARDER » (indice, à examiner). Dans le doute, « À REGARDER » : un contrôle qui bloque à tort pousse à le contourner. Un seuil ou un mot d'encadré vient du profil (`profil.json`), reçu en argument.
3. Un test dans `tests/test_phase2b_controles.py`, avec un cas qui déclenche et un cas voisin qui ne déclenche pas.
4. `<skill>/regles/<profil>/2b-relire-le-texte.md` : si le contrôle a une limite connue (il ne lit pas les schémas, par exemple), dire au relecteur ce qu'il reste à vérifier.
5. Si le contrôle vérifie une règle de rédaction, la règle est déjà dans `<skill>/regles/<profil>/` : ne pas la répéter ailleurs.
