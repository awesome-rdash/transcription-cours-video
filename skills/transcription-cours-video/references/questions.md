# Les questions de l'étape 0

À poser en un seul message, comme le dit `etapes/0-preparer.md`.

1. **Vidéos**, s'il y en a plusieurs : lesquelles faire, même si l'utilisateur a donné le lien de tout le cours. Annoncer :
   - les titres suspects (`etapes/0-preparer.md`) : ce que la vidéo semble contenir, et la vidéo voisine à ajouter si le début ou la fin d'un cours demandé paraît s'y trouver ;
   - la durée totale ;
   - le temps de calcul : environ 27 min par heure de cours sur un processeur courant avec `large-v3-turbo`, bien plus avec `large-v3` ; l'étape 3 le mesure ;
   - la place : environ 50 Mo par heure d'audio, 150 Mo à 1 Go par heure de vidéo.
2. **Droits** : a-t-il l'accord de l'intervenant, de l'auteur ou de la plateforme (ou une licence qui le permet), et à quelles conditions ?
   - Noter la réponse telle quelle (`accord`, `partage`) et la respecter.
   - Si le support porte une mention (« ne peut être reproduit ni diffusé… »), la signaler et l'ajouter à `partage`.
   - L'audio est toujours gardé. S'il doit être mis en ligne, par exemple sur un site, l'accord doit le dire : transcrire et diffuser la voix de quelqu'un sont deux choses.
   - Dire que l'audio est transcrit sur sa machine, mais que **le texte et les images des diapos sont lus par Claude, donc envoyés à Anthropic** : un accord « rien ne sort de chez toi » ne couvre pas cela.
3. **Support projeté** : a-t-il le fichier des diapos montrées dans la vidéo ? S'il en existe un sur la page du cours, le dire.
   - PDF de préférence, une diapo par page ; sinon PPTX, PPT ou ODP (il faut alors LibreOffice).
   - Ses pages remplacent les captures de la vidéo : images nettes, et termes techniques mieux reconnus.
   - **Autres documents** utiles, facultatifs : notes, polycopié, glossaire.
4. **Sous-titres existants**, s'il y en a : partir d'eux ou transcrire. Fournis par l'auteur, ils valent souvent mieux que Whisper ; automatiques, ils sont plutôt moins bons.
5. **Deux emplacements**, qui peuvent être le même. Si une règle d'`emplacements` s'applique, ne pas demander : annoncer les deux chemins complets, que la personne peut corriger pour cette fois. Sinon, les expliquer, et si elle range toujours ce type de contenu ainsi, proposer d'en garder la règle.
   - **Fichiers de travail** : le dossier complet du cours (`.md`, images, données de reprise, audio et vidéo). Conseiller un dossier local, hors Google Drive, OneDrive ou autre synchronisation : fichiers lourds et réécrits sans cesse. Il doit rester en place, sinon le cours n'est plus reconnu comme fait.
   - **Fichiers finaux** : une copie du texte rédigé, avec ses images, du résumé, et du PDF s'il est voulu. C'est ce qu'on lit, range ou donne à une autre IA ; un dossier synchronisé convient. Le PDF peut y aller seul, si le texte rédigé doit rester avec les fichiers de travail.
6. **Vidéo** : la garder ou la supprimer à la fin. L'audio est toujours gardé.
7. **PDF** : en veut-il un, en plus des fichiers `.md` ? Si oui, protégé par un mot de passe ou non. Dire qu'il demandera de trancher les passages douteux. La page de réécoute (question 12) est proposée avec ou sans PDF.
8. **Informations du cours**, avec ou sans PDF, même pour une simple transcription : elles vont dans `fiche-technique.json`, et sur la page de garde s'il y a un PDF. Dans la même question, lister ce qui a été trouvé et ce qui manque.
   - Toujours : intervenants, auteurs du support, organisme, nom de la personne qui réalise le document.
   - Pour un cours, aussi : diplôme, année, semestre, UE, type et numéro de séance. Ne citer que ce qui a un sens pour ce contenu : pas de semestre pour une conférence.
   - Une information inconnue reste vide, sa ligne disparaît ; ne jamais la deviner.
9. **Adresse du flux**, seulement pour une plateforme avec compte : elle peut s'ouvrir sans connexion.
   - Panopto : elle passe toujours par le presse-papiers, sans que Claude la voie. Prévenir que son contenu sera remplacé.
   - Autre plateforme : prévenir si elle doit passer par la conversation ; si l'utilisateur ne le veut pas, suivre `references/plateformes/presse-papiers.md`.
10. **Modèle de transcription**, `large-v3-turbo` par défaut :
    - **`large-v3-turbo`** : plus rapide, avec un risque d'erreurs. Dire que chaque passage douteux aura une deuxième lecture automatique ;
    - **`large-v3`** : meilleur sur certains termes médicaux, mais à l'essai il a sauté des passages et en a inventé un ; environ 7 fois plus lent sur une carte de 2 Go. Il demande une carte graphique, de préférence avec plus de 2 Go de mémoire. Sans elle, le calcul se fait sur le processeur : le dire.
11. **Sources externes**, non par défaut : chercher aussi les doutes, les écarts et les termes techniques absents des diapos dans des sources fiables ? Conseillé si la personne écoute le cours (question 12). Citer celles qui serviraient, dans l'ordre de `<regles>/2b-verifier-dans-des-sources.md`.
    - Aucune ne couvre le sujet : proposer l'organisme qui fait autorité, le texte officiel ou le manuel de référence.
    - Une source que la personne ajoute ou approuve se garde dans les `sources` des réglages.
    - Dire que les termes cherchés partent sur internet, jamais le nom de l'intervenant ni le texte du cours.
12. **Écoute humaine**, à poser même sans PDF : à la fin, veut-elle répondre aux doutes seulement (par défaut), ou écouter tout le cours et corriger le texte au passage ? Expliquer :
    - la même page sert aux deux, et elle peut s'arrêter et reprendre plus tard ;
    - tout écouter prend au moins la durée du cours, mais c'est le seul moyen de trouver une erreur plausible, dite seulement à l'oral ;
    - sans écoute, les fichiers et le PDF disent « Pas de relecture humaine ». Une écoute partielle est indiquée comme telle.
