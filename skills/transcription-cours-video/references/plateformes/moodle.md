# Moodle

La page d'un cours Moodle ne contient en général que des liens vers les vidéos.

1. L'utilisateur ouvre la page du cours et se connecte.
2. La page d'un lien (`/mod/url/view.php?id=<n>&redirect=0`) montre sa cible sans l'ouvrir : lire ainsi tous les liens du cours avec `fetch`, sans en renvoyer les paramètres autres que `id`.
3. Relever les activités vidéo : liens vers Panopto ou un autre hébergeur, vidéos intégrées (`iframe`), fichiers déposés (`/mod/resource/`, `/pluginfile.php/`). Relever aussi le nom du cours, l'UE et l'intervenant pour la page de garde, et les supports PDF proposés, utiles comme support projeté ou document associé.
4. Les supports PDF sont à télécharger par l'utilisateur lui-même : demander surtout celui des diapos projetées, qui donne des images nettes.
5. Pour Panopto, **ouvrir le lien depuis Moodle** et non l'adresse directe : c'est ce passage qui ouvre la session Panopto. Suivre alors `references/plateformes/panopto.md`.
6. Le titre d'une activité est celui du cours **prévu**. Il peut être faux après un changement d'emploi du temps, et le support proposé à côté peut alors être celui d'un autre cours : voir « Le titre affiché peut être faux », `etapes/0-preparer-le-cours.md`.
