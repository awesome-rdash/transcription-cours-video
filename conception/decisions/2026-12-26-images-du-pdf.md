# Les images du PDF (26 décembre 2026)

Demandé par la personne, qui a choisi la disposition sur deux PDF d'exemple. Le PDF se lit sur PC, tablette ou téléphone, il n'est pas imprimé.

- **Diapo à gauche, texte à côté** (100 mm au plus, pour laisser 70 mm au texte), puis dessous s'il est plus long que la diapo.
- **Diapo au texte trop petit : agrandie et centrée, texte dessous.** 135 mm si cela suffit, sinon toute la largeur (178 mm). Le script mesure la hauteur des lignes de texte dans l'image : ni question, ni étape de plus. Une photo ou une radio n'est pas agrandie.
- **Un bloc qui laisserait un blanc sous l'image commence à gauche, dessous** : encadré ou puce plus long que l'image, paragraphe qui commence à son pied. Le CSS ne sait pas le faire : `assets/pdf/placement.js` mesure la page avant l'impression.
- **Rien n'est coupé entre deux pages quand c'est possible** : un paragraphe, une puce, une liste de six puces au plus. La phrase qui annonce une liste reste avec elle, un titre avec son image.
- **Images en JPEG** (qualité 75, 1 600 pixels au plus si agrandie, 1 280 sinon). Les fichiers de `images/` ne changent pas : le texte rédigé et le site s'en servent.

Mesuré : IEC et ARA II passe de 11,5 à 6,5 Mo (50 pages au lieu de 49), Infarctus du myocarde de 21,4 à 4,9 Mo (45 pages au lieu de 49).

La page a donc un script, autorisé par son empreinte dans la règle de sécurité du document : aucun autre ne s'exécute.
