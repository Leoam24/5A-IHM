# Guide de lancement

## Combien de terminaux ?

- **2 terminaux** pour utiliser l'application avec la reconnaissance vocale.
- **3 terminaux** si on veut aussi démarrer PPilot5, le service de synthèse
  vocale.
- **4 terminaux** si on ajoute IvyProbe pour surveiller les messages et tester
  PPilot5.

La reconnaissance vocale est faite par **SRA5**. PPilot5 fait
de la synthèse vocale et l'application ne lui envoie pas automatiquement de
texte à prononcer.

## Préparation

Dans chaque terminal, il faut se placer dans le dossier:
`executable_windows\PaletteMultimodale` :

```bat
cd /d "C:\chemin\vers\TP_final_livrables\executable_windows\PaletteMultimodale"
```

Remplacer le chemin d'exemple par l'emplacement ou le dossier a été extrait.

## Terminal 1 : application

```bat
./PaletteMultimodale.exe
```

La fenêtre de la palette s'ouvre. Laisser ce terminal ouvert.

## Terminal 2 : reconnaissance vocale (SRA5)

```bat
./Lancer_reconnaissance_vocale.bat
```

Un microphone et un moteur SRA5 compatible sont nécessaires. SRA5 envoie ses
messages à l'application sur le bus Ivy `127.255.255.255:2010`.

## Terminal 3 : synthèse vocale (facultatif, PPilot5)

```bat
./Lancer_synthese_optionnelle.bat
```

Ce service n'est pas nécessaire pour reconnaître la voix. Pour tester une
phrase, il faut aussi lancer IvyProbe dans le terminal 4 et y saisir :

```text
ppilot5 Say="Bonjour"
```

## Terminal 4 : surveillance Ivy (facultatif, IvyProbe)

```bat
./Lancer_monitoring.bat
```

Ce terminal affiche les messages du bus Ivy. Il sert au diagnostic et à
l'envoi de la commande de test PPilot5; il n'est pas nécessaire au
fonctionnement normal.

## Exemple d'utilisation

Pour créer une forme, dire « créer rouge », tracer une forme dans la zone de
dessin, puis cliquer sur son emplacement dans la palette. Pour déplacer ou
supprimer une forme, dis « déplacer » ou « supprimer », puis effectuer les clics
indiqués par l'application.

