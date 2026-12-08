# Palette multimodale

## Utiliser l'application autonome

Depuis la racine du dépôt, lancez `executable_windows\PaletteMultimodale.exe`.
L'interface et SRA5 démarrent ensemble ; il n'est pas nécessaire d'installer
Python ni d'ouvrir plusieurs terminaux. Au premier lancement, l'exécutable
extrait ses composants dans `%LOCALAPPDATA%\PaletteMultimodale`.

## Utilisation

- Pour créer une forme, dites par exemple « Crée une forme rouge », tracez un
  cercle, un rectangle, un triangle ou un losange dans la zone de dessin, puis
  cliquez sur sa position dans la palette.
- Pour déplacer une forme, dites « Déplace cette forme ici », sélectionnez-la
  dans la palette, puis cliquez sur sa nouvelle position.
- Pour la supprimer, dites « Efface cet objet », puis sélectionnez la forme.

Les couleurs disponibles par la voix sont rouge, vert, bleu, orange, jaune,
violet, rose, noir, blanc, gris, marron et turquoise. Plusieurs conjugaisons
et formulations sont acceptées. Un microphone est requis pour la voix ;
gestes et clics restent disponibles sans reconnaissance vocale.

## Mode développement

Depuis ce dossier, avec Python, Tk et Ivy installés :

```bat
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ivy-python==4.0
.\.venv\Scripts\python.exe app.py
```

Dans un second terminal, démarrez SRA5 pour relier la reconnaissance vocale à
l'application :

```bat
.\sra5.exe -b 127.255.255.255:2010 -g multimodal.grxml -p on
```

IvyProbe est facultatif pour le diagnostic. PPilot5 est un moteur de synthèse
vocale séparé et n'est pas appelé automatiquement par l'application.

Pour reconstruire l'exécutable autonome et lancer les tests, consultez
[`code_source/README.md`](../README.md).
