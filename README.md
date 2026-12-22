# Mystère sonore – Édition des Fêtes

Jeu familial statique en français. Chaque équipe écoute les sons et écrit ses réponses sur papier. Les 12 sons synthétiques de démonstration peuvent être remplacés avant la fête.

## Préparer une partie sous Windows

Installez Python 3.11 ou plus récent. Dans PowerShell, ouvrez le dossier du projet et lancez

```powershell
python -m pip install -r requirements.txt
```

Le paquet imageio-ffmpeg fournit FFmpeg sous Windows. Pour installer aussi la commande système, utilisez `winget install --id Gyan.FFmpeg -e`, rouvrez PowerShell et vérifiez avec `ffmpeg -version`. Le script utilise cette commande en priorité.

Placez les MP3, M4A, WAV, OGG et AAC dans un dossier privé hors du projet. Seul le premier niveau est lu. Préfixez les fichiers par des nombres pour choisir l’ordre naturel (2 avant 10). Travaillez avec des enregistrements que vous pouvez publier.

```powershell
python preparer_sons.py "C:\Jeux\Originaux"
python generer_pdf.py
```

Les originaux restent intacts. Conservez le nouveau fichier correspondance-*.csv dans le dossier source. Il contient les réponses potentielles. Ne le partagez pas. Les CSV sont ignorés par Git. Ne placez jamais de corrigé dans le dossier servi, même si Git l’ignore.

Chaque préparation remplace la série numérotée dans sons/ et retire les anciens numéros en trop. FFmpeg normalise le volume, garde la première piste audio et retire les illustrations, chapitres et balises. Vérifiez à l’écoute qu’aucun indice involontaire ne subsiste. Le fichier sons.json liste les noms numérotés dans sons et identifie la série par version. Une nouvelle version remet les compteurs à zéro.

Imprimez feuille-de-reponses.pdf (18 lignes maximum par page) et code-qr-jeu.pdf au format lettre. Les PDF restent locaux. Pour un autre dépôt, précisez l’adresse complète avec `python generer_pdf.py --url https://compte.github.io/depot/`.

## Essais

Ouvrez index.html avec Live Server dans VS Code ou lancez `python -m http.server 8000 --bind 127.0.0.1` puis ouvrez http://127.0.0.1:8000/. L’ouverture directe par double-clic empêche le chargement du JSON.

- Sur ordinateur, Safari sur iPhone et Chrome sur Android, ouvrez un numéro. Appuyez sur lecture, testez pause, déplacement et reprise depuis le début.
- Pendant la lecture, changez de numéro avec les flèches ou balayez le lecteur horizontalement hors du curseur. Vérifiez le silence après chaque changement et au retour. Testez les deux extrémités.
- Une coche apparaît dès le début de la lecture. Rechargez la page puis annulez et confirmez la réinitialisation. La progression reste propre au navigateur et à l’adresse du site si le stockage local est autorisé.
- Essayez une série de 1 puis de 19 fichiers et contrôlez le compteur et la pagination. Régénérez la série finale et les PDF avant publication.

## GitHub Pages

Dans Settings → Pages, sélectionnez Deploy from a branch, main et / (root), puis Save. Le fichier .nojekyll désactive Jekyll. Pour mettre à jour la partie après préparation, vérifiez la liste des fichiers avant validation.

```powershell
git add sons sons.json
git status
git commit -m "Actualiser les extraits"
git push origin main
```

Attendez la fin du déploiement dans Actions. Ouvrez https://desautm.github.io/mystere-sonore/ sans connexion à GitHub puis scannez l’affiche sur téléphone avant de la distribuer. Les MP3 sont publics et les anciennes séries peuvent rester dans l’historique Git. Aucun compte joueur, serveur applicatif ou service audio tiers n’est requis.
