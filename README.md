# Palette multimodale

Application Windows de dessin qui combine gestes, commandes vocales et clics
pour créer, déplacer et supprimer des formes.

Réalisée par **Léo AHMED MUSHTAQ** et **Abdelhakim HAYATE** dans le cadre du
[sujet de TP](https://github.com/truillet/upssitech/blob/master/SRI/5A/IHM/TP/lab3-5_fusion.md).

## Lancer l'application

Double-cliquez sur [`executable_windows\PaletteMultimodale.exe`](executable_windows/PaletteMultimodale.exe).
L'exécutable démarre l'interface et la reconnaissance vocale automatiquement.
Il n'est pas nécessaire d'installer Python, de préparer un environnement ou
d'ouvrir des terminaux.

Au premier lancement, les composants intégrés sont extraits dans
`%LOCALAPPDATA%\PaletteMultimodale`. Les lancements suivants réutilisent ces
fichiers. Un microphone est nécessaire pour les commandes vocales ; les gestes
et les clics restent disponibles sans microphone.

## Utilisation

- **Créer** : dites par exemple « Crée une forme rouge », tracez la forme dans
  la zone de dessin, puis cliquez sur son emplacement dans la palette.
- **Déplacer** : dites « Déplace cette forme ici », sélectionnez la forme dans
  la palette, puis cliquez sur sa nouvelle position.
- **Supprimer** : dites « Supprime cet objet », puis sélectionnez la forme.

Les couleurs vocales reconnues sont rouge, vert, bleu, orange, jaune, violet,
rose, noir, blanc, gris, marron et turquoise. La grammaire accepte différentes
conjugaisons et formulations.

L'outil de surveillance Ivy et PPilot5 ne sont pas nécessaires au lancement
normal. PPilot5 n'est pas démarré par l'application et la synthèse vocale n'est
pas utilisée automatiquement.

Pour les détails d'utilisation, consultez le [guide de lancement](GUIDE_LANCEMENT.md).
Les informations sur le code source, la reconstruction et les tests sont dans
[`code_source/README.md`](code_source/README.md).