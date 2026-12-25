# Backlog

Ce que la personne a demandé pour le skill, et qui n'est pas encore fait. Une entrée faite est retirée d'ici ; si elle change le comportement du skill, sa décision va dans `conception/decisions/`. Les lots du refactor en trois phases sont dans `conception/plans/2026-12-25-refactor-trois-phases.md`, pas ici.

## 1. Deuxième écoute dans l'encadré Écart

Demandé le 25 décembre 2026. À faire après le lot G.

L'encadré d'un point ouvert recopie la ligne « Relecture automatique (<modèle>) : … », qui répète souvent l'oral. La remplacer par une ligne courte, avec une icône d'écoute et sans le nom du modèle :

- elle a entendu la même chose : « 🎧 La deuxième écoute a entendu la même chose. » ;
- elle a entendu autre chose : « 🎧 Deuxième écoute : « … » ».

La ligne « Conseil : … » suit, comme aujourd'hui.

- **Où** : `scripts/phase3/markdown/encadrer_points_ouverts.py`, pour le PDF et « Cours complet rédigé ». Dans le PDF, une icône dessinée comme celles de `assets/icones/`.
- **Ne change pas** : le tableau « Corrections et doutes » et la page d'écoute gardent la ligne entière.
- **Règle, validée par la personne le 25 décembre 2026** : c'est « la même chose » si tous les mots de la première écoute se retrouvent dans la deuxième, à la suite et dans le même ordre, sans compter les majuscules ni la ponctuation. Au moindre mot, chiffre ou négation différent, montrer le texte.

## 2. Titres numérotés dans « Cours complet rédigé »

Demandé le 25 décembre 2026. À faire après le refactor. Sert au générateur de cartes, qui repère chaque connaissance par la page du cours.

- Chaque partie porte un numéro, mis par le script et non par le rédacteur.
- Chaque diapo porte son numéro et la page du PDF du cours. Ne pas inventer une page incertaine ; nommer le fichier s'il y a plusieurs supports.
- Une diapo sur laquelle rien n'est dit n'apparaît pas.
- Ce qui appartient à un autre cours n'apparaît pas.

## 3. Couper les blancs de l'audio

Demandé le 25 décembre 2026. À faire après le refactor.

Couper le blanc du début, celui de la fin, et la pause entre deux cours d'une même vidéo.

- L'original est toujours gardé : la coupe est une copie.
- Couper décale toutes les heures : diapos, paroles, corrections, marques ⚠, position d'écoute. L'heure dans la vidéo d'origine doit rester retrouvable.
- Le premier mot transcrit ne suffit pas pour trouver le début : un mot isolé peut précéder plusieurs minutes de blanc.

## 4. Pages du support refusées pour une différence de couleur

Demandé le 25 décembre 2026. À faire après le refactor. Sans urgence : le texte des cours est juste.

Dans « Introduction aux biostatistiques et à l'épidémiologie » (UE 1.2), les 67 diapos gardent l'image de la vidéo (`pris: capture`) au lieu de la page du PDF. La page trouvée est pourtant la bonne pour les 5 diapos comparées à l'œil (6, 17, 28, 39, 50).

- **Où** : `scripts/phase1/support/apparier_pages_captures.py`, `apparier()`. Une page est prise d'office si trois conditions sont réunies. Calcul refait sur les 67 diapos au commit `7c69ebe` :
  - `note >= SEUIL` (0,9) : 61 réussissent, 6 échouent (18, 37, 38, 51, 57, 63) ;
  - avance sur la deuxième page `>= MARGE` (0,03) : 67 réussissent ;
  - `retouche() < RETOUCHE` (10) : les 67 échouent (minimum 11,7, médiane 15,1). C'est le seul blocage pour 61 diapos.
- **Explication probable, pas vérifiée** : le bandeau rouge n'a pas la même teinte dans la vidéo et dans le PDF, et `retouche()` prend cet écart pour une annotation.
- **Piste** : distinguer l'écart qui revient au même endroit sur presque toutes les diapos (décor) de celui propre à une diapo (annotation, contenu pas encore affiché). Par exemple, retirer l'écart médian du cours, carré par carré, avant de comparer à `RETOUCHE`. Monter seulement `RETOUCHE` laisserait passer de vraies annotations.
- **À vérifier** :
  - une diapo vraiment annotée reste en capture, et les 6 diapos à note faible aussi, sauf preuve du contraire ;
  - un test pour l'annotation, un pour le décalage de teinte ;
  - combien des 307 diapos en capture avec une note d'au moins 0,9 (50 cours rédigés, dont 61 diapos ici) ont la même cause ;
  - rien ne change sans raison sur les quatre cours témoins.
- **Cours déjà faits** : la correction ne les change pas. Il faudra relancer le rattachement du support, l'assemblage et l'export, à la demande de la personne.

## 5. Prévenir dès le départ si le support ne correspond pas à la vidéo

Demandé le 26 décembre 2026. À faire après le refactor.

Quand le support donné n'est pas celui montré dans la vidéo, le dire à la personne et attendre sa réponse, avant la transcription et la rédaction.

- **Cas réel** : « Tuberculose » (UE 2.5, CM 17). Vidéo du 20/11/2025, 83 diapos ; PDF daté du 26/11/2026, 56 pages. Aucune page sûre, 8 pages proposées dont 4 fausses. Rien n'a été signalé.
- **Second cas** : « Méningites et encéphalites » (UE 2.5, CM 16). Vidéo du 20/11/2025, PDF créé le 27/11/2026.
- **La règle** :
  1. L'image correspond pour la plupart des diapos : support bon, pas d'alerte.
  2. L'image échoue : recadrer les marges et les bandes, découper les pages à plusieurs diapos, comparer de nouveau, puis comparer le texte.
  3. L'image et le texte échouent : alerte.
  4. L'image échoue et il y a trop peu de texte pour juger : montrer quelques paires d'images à la personne.
- **L'image réussie est une preuve, son échec n'en est pas une.** Regardé le 26 décembre 2026 : sur les 14 cours sans aucune page sûre, 12 ont le bon diaporama. L'image y échoue à cause de marges ou de proportions différentes, de deux diapos par page, ou de la fenêtre du logiciel filmée. Alerter sur l'image seule donnerait 12 fausses alertes.
- **Le texte** (part des diapos d'au moins 6 mots de 4 lettres ou plus, dont 80 % des mots se retrouvent dans une page) : avec le mauvais PDF, 5 sur 36 (« Tuberculose ») et 4 sur 46 (« Méningites ») ; avec un bon PDF, presque toutes. « Généralités du handicap » (2 diapos) et « Traumatologie du membre supérieur » (aucune) ont trop peu de texte.
- **Une ancienne version du bon cours** : sur « Tuberculose », le PDF de 2023 donne 42 images sur 83 à 0,9 ou plus, contre 81 avec celui de novembre 2025 et 0 avec celui de 2026 (comparaison simplifiée). Le texte la laisse presque passer : 32 sur 36. Signaler donc aussi une réussite partielle de l'image, avec les diapos sans page et les dates.
- **Message voulu** : les deux dates si elles sont connues, le nombre de diapos retrouvées, quelques exemples, puis le choix : donner un autre fichier, garder celui-ci comme simple document, ou continuer sans support.
- **Ne pas bloquer à tort** : un support peut être partiel, ou fait d'images sans texte. Prévenir, jamais refuser.
- **À vérifier d'abord** : 5 autres cours ont entre 1 % et 49 % de pages sûres, pas encore regardés : « Processus infectieux, fièvre et septicémie », « Handicap de l'enfant », « Populations spéciales, personnes âgées », « Introduction à la santé publique », « Cellules et tissus, cellules et noyaux (2) ». Les regarder pour régler les seuils.
- **Quand** : le rapprochement diapos et pages se fait dès le départ, en phase 1, avant de transcrire. Jamais une fois le cours rédigé, quand il peut déjà servir au PDF ou aux cartes.
  1. Support reçu : comparer sa date à celle de la vidéo.
  2. Diapos extraites : rapprocher les pages, puis prévenir selon la règle ci-dessus.
  3. Tant que la personne n'a pas répondu, ni transcription, ni rédaction, ni export de ce cours. Les autres cours d'un lot continuent.
- **Aujourd'hui** : `etapes/1-extraire-les-diapos.md` pose déjà le support en phase 1, mais rien n'arrête la suite si presque aucune page ne correspond.
- **Deux exceptions à traiter** :
  - vidéo au titre suspect : son support attend la répartition, qui a besoin de la transcription. Le rapprocher juste après, avant de rédiger ;
  - support reçu plus tard : même contrôle à ce moment-là. Le cours déjà rédigé s'est peut-être appuyé sur un autre document : le dire, et ne pas exporter avant la réponse.
