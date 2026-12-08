# Guide de lancement

## Utilisation normale

1. Sur Windows, double-cliquez sur `executable_windows\PaletteMultimodale.exe`.
2. L'application démarre son interface et le moteur de reconnaissance vocale.
3. Au premier lancement, les fichiers nécessaires sont extraits dans
   `%LOCALAPPDATA%\PaletteMultimodale`. Aucune installation de Python ni
   ouverture de terminal n'est requise.

Un microphone est requis pour la voix. Si la reconnaissance vocale est
indisponible, les gestes et les clics restent utilisables. Fermer la fenêtre
arrête aussi le moteur vocal démarré par l'exécutable.

## Commandes et interactions

La grammaire accepte notamment les commandes suivantes :

- **Créer** : « Crée une forme rouge », « Je voudrais dessiner une forme bleue ».
  Tracez ensuite un cercle, rectangle, triangle ou losange dans la zone de
  dessin, puis cliquez sur la position souhaitée dans la palette.
- **Déplacer** : « Déplace cette forme ici ». Sélectionnez la forme dans la
  palette, puis cliquez sur sa nouvelle position.
- **Supprimer** : « Efface l'objet, s'il te plaît ». Sélectionnez la forme à
  supprimer.

Les couleurs reconnues sont rouge, vert, bleu, orange, jaune, violet, rose,
noir, blanc, gris, marron et turquoise. Les couleurs peuvent aussi être
prononcées seules pour compléter une commande de création.

## Dépannage

- Si l'application signale que la reconnaissance vocale n'a pas démarré,
  vérifiez que le microphone est connecté, sélectionné et autorisé dans les
  paramètres Windows.
- En cas d'erreur de l'interface, le journal Python est écrit dans
  `%LOCALAPPDATA%\PaletteMultimodale\application.log`.
- IvyProbe est un outil de diagnostic et n'est pas nécessaire au fonctionnement
  normal. PPilot5 est un moteur de synthèse vocale distinct ; il n'est pas lancé
  par l'application et aucun texte ne lui est envoyé automatiquement.

Pour reconstruire l'exécutable ou lancer les tests, consultez
[`code_source/README.md`](code_source/README.md).
