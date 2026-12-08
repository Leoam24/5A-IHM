# Code source et reconstruction

## Contenu

- `TP_final` contient l'application Python, ses modèles et les exécutables
  vocaux utilisés par le projet. Le code est basé sur le commit
  `c6306b91a325d0235d5ebe2938d9a7bbc7e28f4d` ; la grammaire et le traitement
  des commandes vocales ont depuis été enrichis.
- `dependances` contient Ivy 4.0 et ses informations de licence.
- `conditionnement` contient le constructeur de l'exécutable Windows.
- `validation` contient les tests du moteur et de l'interface.

## Lancement recommandé

Depuis la racine du dépôt, double-cliquez sur
`executable_windows\PaletteMultimodale.exe`. Cet exécutable autonome embarque
Python, Tk, Ivy, le modèle de gestes, la grammaire et SRA5. Il lance
l'interface et la reconnaissance vocale sans installation Python ni terminaux
supplémentaires. Au premier lancement, ses composants sont extraits dans
`%LOCALAPPDATA%\PaletteMultimodale`.

## Lancer les sources pour le développement

Depuis `code_source\TP_final`, avec Python et Tk disponibles :

```bat
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ivy-python==4.0
.\.venv\Scripts\python.exe app.py
```

Pour tester la voix en mode développement, ouvrez un second terminal dans le
même dossier et lancez :

```bat
.\sra5.exe -b 127.255.255.255:2010 -g multimodal.grxml -p on
```

IvyProbe est facultatif. PPilot5 est un outil de synthèse vocale indépendant :
il n'est pas lancé automatiquement par l'application.

## Reconstruire l'exécutable Windows

Sur Windows, utilisez CPython 3.12 avec Tk et le compilateur `csc.exe` de .NET
Framework. Depuis `code_source\conditionnement` :

```bat
python construire_portable.py --python-home C:\Python312
```

Le résultat est `executable_windows\PaletteMultimodale.exe`. Pour choisir un
autre chemin de sortie :

```bat
python construire_portable.py --python-home C:\Python312 --output C:\sortie\PaletteMultimodale.exe
```

## Tests

Depuis la racine du dépôt, les tests de comportement utilisent Python 3 :

```bat
py -3 -X utf8 code_source\validation\test_comportement.py
```

Le contrôle des composants intégrés se lance avec :

```bat
executable_windows\PaletteMultimodale.exe --check
```

Ce contrôle valide le runtime, Tk, Ivy et le modèle de gestes ; il ne teste pas
la capture réelle du microphone ni la reconnaissance vocale SRA5.
