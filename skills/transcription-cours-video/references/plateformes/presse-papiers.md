# Presse-papiers

Pour une adresse signée, ou si l'utilisateur ne veut pas qu'elle passe par la conversation. Prévenir que cela remplace ce qu'il a copié. Ajouter à la page, par script, un bouton qui la copie, sans la renvoyer dans le résultat.

```js
const b = document.createElement('button');
b.textContent = 'Copier pour la transcription';
b.style = 'position:fixed;top:10px;left:10px;z-index:99999;padding:12px;font-size:16px';
b.onclick = () => navigator.clipboard.writeText(adresse).then(() => { b.textContent = 'Copié'; });
document.body.append(b); 'bouton ajouté'
```

Cliquer dessus, puis lancer `1-recuperer-video.py audio <cours> presse-papiers`, qui lit l'adresse et vide le presse-papiers. Signaler que l'historique du presse-papiers (Windows + V) peut en garder une copie s'il est activé.
