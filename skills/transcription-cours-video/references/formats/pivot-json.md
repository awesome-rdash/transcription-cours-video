# Le pivot d'un cours : `pivot.json`

À la racine du dossier du cours. Un seul fichier JSON porte tout ce qu'il faut pour montrer un cours ailleurs, sur un site par exemple : informations, texte diapo par diapo, résumé, paroles horodatées, points douteux, corrections. Un programme qui le lit n'a besoin d'aucun fichier Python du skill, ni d'aucun autre fichier du cours que ceux qu'il désigne (images, audio).

**Qui l'écrit** : `2b-assembler-pivot.py`, qui le refait en entier à chaque fois. Ne jamais le modifier à la main. Après une information, un lot ou une décision changés, relancer l'assemblage. Il n'est pas écrit, et l'ancien est retiré, tant que la relecture complète par l'IA n'est pas notée ou que le contrôle trouve quelque chose « À CORRIGER ».

**Conventions**

- Les temps et les durées sont en secondes, depuis le début du cours. Les dates sont au format ISO 8601.
- Les chemins partent du dossier du cours et s'écrivent avec `/`.
- Dans `etat`, `diapos`, `points` et `corrections`, toutes les clés sont toujours là : `null`, un texte vide ou une liste vide disent qu'il n'y a rien. Ailleurs, une information inconnue est absente, jamais vide.
- N'y sont pas, exprès : l'état de l'autorisation, les chemins de la machine, les réglages et les noms des fichiers exportés (PDF par exemple). Ces noms sont dans la copie de ce fichier que porte le dossier d'export, et là seulement (`references/formats/dossier-d-export.md`). Rien n'est donc à retirer avant de s'en servir. Il contient le travail d'autrui : `cours.partage` dit à quelles conditions il se partage.

## Racine

| Clé | Contenu |
|---|---|
| `format` | numéro de ce format, `2`. Voir « Version », à la fin |
| `id` | identifiant stable du cours, le même que `cours.id` |
| `profil` | les règles d'écriture suivies, `cours-ifsi` par exemple |
| `etat`, `outil`, `cours`, `transcription`, `redaction`, `verification` | objets, décrits plus bas |
| `reperes`, `explications` | comment reconnaître et expliquer les encadrés et les marques du texte |
| `fichiers` | les entrées du cours |
| `resume` | le résumé, en Markdown : un titre `##` par partie, avec le même numéro que dans `diapos`, puis des puces |
| `diapos` | le texte, une entrée par diapo, dans l'ordre |
| `corrections` | toutes les corrections, tous les doutes et tous les écarts, dans l'ordre du cours |

## `etat`

| Clé | Contenu |
|---|---|
| `version` | `provisoire` ou `definitif`. Calculé, jamais choisi |
| `raisons` | pourquoi `provisoire` : des phrases courtes, à afficher telles quelles. Points à trancher, retours de la page d'écoute pas reportés, passages douteux pas encore réécoutés, écoute humaine prévue mais pas faite, ou partielle. Vide si `definitif` |
| `assemble_le` | date et heure de l'assemblage |
| `niveau`, `relecture_ia` | le niveau de relecture demandé : 1 (relu par l'IA), 2 (avec l'écoute de tout le cours par la personne) ou 3 (avec aussi des sources externes). Il ne dit pas ce qui est fait : voir `raisons`, `relecture_humaine` et `sources_consultees`. Puis le modèle qui a relu tout le texte ; `aucune` si cette relecture n'a pas pu se faire |
| `relecture_humaine` | `par` (absent ou `null` si le nom est inconnu), `date`, `ecoutees` sur `total`, `unite` (`diapo` ou `partie`) ; `null` si personne n'a relu |
| `points_ouverts` | nombre de doutes et d'écarts sans décision |

## `cours`

| Clé | Contenu |
|---|---|
| `id`, `titre`, `type`, `numero` | `type` : CM, conférence, formation… `numero` : celui de la séance dans l'UE |
| `semestre`, `ue_numero`, `ue_nom`, `diplome`, `annee_etude`, `annee_universitaire`, `organisme` | où se place le cours ; `organisme` : l'université |
| `perimetre` | le grand ensemble où se range le cours, « IFSI » par exemple |
| `arborescence` | sa place dans ce périmètre, du plus large au plus précis : une liste de `dossier` (« UE 2.11 Pharmacologie ») et `fichier` (« UE 2.11 »), ce que chaque élément donne au nom d'un dossier et à celui des fichiers |
| `intervenants`, `auteurs_support` | qui parle, et qui a fait les diapos : des listes de `nom` et `statut` (absent si inconnu). `Dr` et `Pr` s'affichent devant le nom, le reste entre parenthèses |
| `date_video`, `duree`, `lien`, `fichier` | de l'enregistrement : sa date, sa durée, l'adresse de la page de la vidéo, ou le nom du fichier donné |
| `duree_du_cours`, `date_acces`, `ressource`, `realise_par`, `partage` | la durée à afficher, de la première à la dernière parole, sans les blancs du début et de la fin (absente d'un pivot assemblé avant la 0.16.0 : montrer `duree`) ; quand la vidéo a été récupérée, le document associé, qui a produit ce texte, les conditions de partage |
| `manques` | ce que le texte ne contient pas (passage inaudible, enregistrement coupé) : une liste, ou un seul texte dans un ancien cours |
| `extraits` | dans un cours recomposé, les vidéos d'origine : `id`, `titre`, `lien`, `date_video`, `debut` et `fin` dans cette vidéo |
| `repartie_dans` | dans une vidéo répartie, les `id` des cours qui en sont tirés, à montrer à sa place |

## `outil`, `transcription`, `redaction`, `verification`

| Clé | Contenu |
|---|---|
| `outil`, `version`, `auteur`, `licence`, `depot` | dans `outil` : son nom, la version qui a assemblé ce pivot, et l'outil lui-même (la licence n'est pas celle du cours) |
| `version_outil`, `date`, `logiciel`, `modele`, `langue`, `materiel`, `appareil`, `duree_audio`, `calcul_s`, `mots` | dans `transcription`. `logiciel` manque si le cours est parti de sous-titres, `version_outil` avant la 0.10.0 |
| `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele`, `relecture_humaine`, `lots` | dans `redaction` : le modèle de chaque tâche, la même relecture humaine que dans `etat`, le nombre de lots rédigés |
| `corrections`, `doutes`, `ecarts`, `doutes_maintenus`, `sources`, `sources_consultees` | dans `verification` : quatre nombres ; la liste des sources citées (`titre`, `lien`), chacune une fois ; celle des sources ouvertes, même sans résultat (`titre`, `origine`, `points_cherches`, `points_trouves`). Cette dernière est vide si aucune n'a été ouverte, absente si rien n'a été noté |

## `reperes` et `explications`

`reperes` : les encadrés, dans l'ordre où une légende les explique.

| Clé | Contenu |
|---|---|
| `mot`, `genre` | un paragraphe qui s'ouvre par `mot` en gras, avec ou sans 🗣 devant, est un encadré ; `genre` nomme son style et son icône |
| `sens`, `ancien` | son explication, en HTML simple (`<b>`) ; ou `ancien` à `true` : un mot qui n'est plus écrit, à reconnaître sans l'expliquer |

`explications` : les phrases d'une légende ou d'une notice.

| Clé | Contenu |
|---|---|
| `repere_oral`, `gras` | `signe` (🗣) et `sens` ; ce que veut dire le gras |
| `legendes` | une phrase par sorte de marque, à n'afficher que si elle sert : `oral` (le cours a des images), `valeur` (il y a du gras), `doute` (un doute maintenu, dans le texte ou le résumé), `ecart` (un encadré Écart) |
| `a_savoir` | avertissements pour le lecteur. `{corrections}` y est à remplacer par le titre donné à la liste des corrections |

## `fichiers`, ceux qui existent

| Clé | Contenu |
|---|---|
| `audio`, `texte_des_documents` | l'enregistrement, le texte tiré des documents donnés |
| `video`, `support`, `documents`, `sous_titres` | des listes : un cours peut avoir plusieurs vidéos ; les fichiers donnés pour ce cours, tels que reçus (support projeté, autres documents, sous-titres). Un cours d'avant leur conservation ne les a pas tous |
| `image_de_l_organisme` | son logo |

## `diapos`

| Clé | Contenu |
|---|---|
| `n`, `titre`, `debut`, `image` | numéro, titre (`null` si inconnu), moment où elle s'affiche, image ou `null`. Un cours sans diapo est coupé en parties de dix minutes, sans image |
| `support` | la page du support qui lui correspond : `fichier` (son nom), `page` (son rang dans ce fichier, pas le numéro imprimé), `pris` : `page` si l'image vient du support, `capture` si elle vient de la vidéo, et `page_sure`. À `false`, cette page n'est qu'une supposition : ne pas la citer. `null` sans page trouvée |
| `parties` | les titres de grande partie qui s'ouvrent avec cette diapo, à afficher avant elle. Leur numéro est dedans (« 3. Cancer ») : ne pas en ajouter |
| `texte` | le texte rédigé, en Markdown ; vide si rien n'en a été dit |
| `blocs` | `texte` découpé en paragraphes et en puces, dans l'ordre : `id` (« d9-b4 », refait à chaque assemblage : ne pas s'y fier d'une version à l'autre), `texte`, et `passages`, une liste de `[début, fin]` où il est dit |
| `points` | les doutes et les écarts de cette diapo |
| `paroles` | ce que la machine a entendu : une liste de `[début, fin, texte]` |

**Lire `blocs`.** Pour suivre l'audio, allumer un bloc entre le `début` et la `fin` de chacun de ses passages, et rien en dehors : l'intervenant parle alors d'autre chose (plaisanterie, question, logistique). Deux passages ne se chevauchent jamais. Le suivant peut être plus haut dans le texte : un complément dit au milieu d'une liste est écrit après elle. `passages` vide : jamais dit à l'oral, ou pas daté. Vide partout : ce cours n'a pas d'heures, ne pas proposer le suivi. Ces heures sont notées par une IA d'après le sens, à une ou deux secondes près.

**Lire `texte`.** 🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. `[⚠ à vérifier, mm:ss]`, ou `h:mm:ss` après une heure : un doute ouvert, à ce moment. Une grande partie qui s'ouvre sans changer de diapo y reste, en titre `##` numéroté. Une liste n'a pas toujours de ligne vide avant elle. Dans un encadré Écart, chaque ligne se lit seule, et la dernière dit ce qui est retenu ou « Doute maintenu : ». Un point ouvert n'a pas d'encadré ici : l'export l'ajoute d'après `points`, un autre programme l'affiche à sa façon ; dans un encadré Question, **Réponse** ouvre la seconde ligne. Dans `resume`, ❓ marque un doute maintenu et ❗ ce sur quoi l'intervenant insiste.

## `points` et `corrections`

| Clé | Contenu |
|---|---|
| `t`, `type` | le moment ; `correction`, `doute` (on ne sait pas ce qui a été dit) ou `ecart` (l'oral, la diapo ou une source se contredisent) |
| `etat` | `ouvert` (personne n'a tranché), `maintenu` (écouté, et resté incertain) ou `tranché`. Dans `points` seulement |
| `sujet` | `terme`, `nom`, `chiffre`, `négation`, `formulation` ou `autre` |
| `entendu`, `origine`, `correction` | ce que la machine a entendu : `entendu` dans `points`, `origine` dans `corrections`, où `correction` dit ce qui le remplace |
| `justification` | les éléments pour décider, un par ligne |
| `recommandation` | la réponse conseillée, qui ne tranche rien. Dans `points` seulement |
| `decision` | ce que la personne a décidé, ou `null` |
| `sources` | les sources ouvertes pour ce point : `titre`, et si on les a `page`, `lien`, et `apport`, ce qu'elle en dit en une phrase. Sans `apport`, montrer `justification` |
| `ecart_source` | `true` si une source change un fait : le texte a alors un encadré Écart, comme pour un doute maintenu. `null` si personne ne l'a dit. Dans `corrections` seulement |

## Version : `2` (`dossier` et `fichier` au lieu de `court` et `long`, `fichiers.transcription` retiré, parties numérotées)

Une clé qui s'ajoute ne change pas `format` : ignorer une clé inconnue. Une clé renommée, retirée, ou qui change de sens ajoute 1 à `format`. Refuser un numéro inconnu, et demander de relancer l'assemblage.
