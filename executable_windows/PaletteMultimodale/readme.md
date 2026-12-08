# Distribution Windows

## Application actuelle

La version recommandée est l'exécutable unique situé dans le dossier parent :
`executable_windows\PaletteMultimodale.exe`. Double-cliquez dessus pour lancer
l'interface et la reconnaissance vocale. Il intègre les fichiers nécessaires ;
le dossier courant n'est pas requis pour son fonctionnement.

Au premier lancement, l'exécutable extrait Python, Tk, Ivy, le modèle de gestes,
la grammaire et SRA5 dans `%LOCALAPPDATA%\PaletteMultimodale`. Aucun Python ni
terminal supplémentaire n'est nécessaire sur le poste utilisateur.

## À propos de ce dossier

Ce sous-dossier conserve les fichiers de l'ancienne distribution décompressée
et des outils de diagnostic. Il n'est pas nécessaire de le copier pour utiliser
l'exécutable autonome. Les instructions de reconstruction et de développement
sont dans [`code_source/README.md`](../../code_source/README.md).
