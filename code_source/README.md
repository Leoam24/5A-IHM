# Sources et reproduction

`TP_final` contient les fichiers originaux du commit
`c6306b91a325d0235d5ebe2938d9a7bbc7e28f4d`, sans les caches Python.
Les scripts et binaires vocaux sont fournis avec leur nom d'origine.
Le fichier vide `ivy_logs.txt` est conserve. Aucune modification du moteur
de fusion ou de son interface n'a ete appliquee.

`dependances` contient Ivy 4.0 extrait de l'environnement TP1 du meme depot,
avec les fichiers de licence et les metadonnees d'origine.

`conditionnement` et `validation` sont des ajouts pour ce dossier de remise.

## Utiliser le code

Depuis TP_final, avec Python et Tk disponibles :

```bat
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install ivy-python==4.0
.venv\Scripts\python.exe app.py
```

## Reconstruire la version Windows

Depuis `code_source/conditionnement`, avec CPython Windows 3.12 contenant Tk :

```bat
python construire_portable.py --python-home C:\Python312 --output C:\sortie\PaletteMultimodale
```

Le script utilise le compilateur csc.exe de .NET Framework 4 dans le dossier
Windows. Il copie le runtime, les sources et les modeles, puis compile le
lanceur C#. La distribution est un dossier autonome, pas un fichier EXE unique.
Utiliser un dossier de sortie neuf pour une reconstruction propre.

## Tests

Depuis la racine du dossier de remise :

```bat
executable_windows\PaletteMultimodale\runtime\python.exe -X utf8 code_source\validation\test_comportement.py
executable_windows\PaletteMultimodale\runtime\python.exe -X utf8 code_source\validation\test_interface.py
executable_windows\PaletteMultimodale\PaletteMultimodale.exe --check
```

Les tests du moteur utilisent les definitions du code original, extraites
par AST, et des doubles pour Ivy et les widgets. Le test d'interface utilise
les vrais widgets Tk avec une fenetre masquee et initialise le vrai bus Ivy.
Il ne valide pas la capture au microphone ni un echange avec SRA5.
