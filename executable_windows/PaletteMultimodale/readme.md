# Guide de Lancement : Moteur de Fusion Multimodale

Le fonctionnement complet du système (Reconnaissance vocale, Synthèse vocale, Monitoring Ivy et Application Principale) nécessite l'exécution simultanée de **4 terminaux**.

---

## 📋 Prérequis

1. **Python 3.x** et environnement virtuel configuré (`mon_env`).
2. Installation de la dépendance Ivy :
   ```cmd
   .\mon_env\Scripts\python.exe -m pip install ivy-python
   ```
3. Fichiers requis dans le dossier du projet :
   * `app.py`
   * `ndollar.py`
   * `multimodal.grxml`
   * `sra5.exe`
   * `ppilot5.exe`
   * `ivyprobe.py`

---

## 🚀 Procédure de Lancement (4 Terminaux)

Ouvrez **4 terminaux distincts** et placez-vous dans le répertoire racine du projet pour chacun d'eux (`cd chemin\vers\TP_final`).

### 🛠️ Terminal 1 : Bus Monitoring (IvyProbe)
Permet de visualiser en temps réel l'ensemble des messages transitant sur le bus logiciel Ivy.
```cmd
.\mon_env\Scripts\python.exe ivyprobe.py
```

### 🗣️ Terminal 2 : Synthèse Vocale (PPilot5)
Gère le retour vocal (feedback audio) du système via Microsoft Hortense.
```cmd
.\ppilot5.exe -b 127.255.255.255:2010 -r Hortense -o "Microsoft Hortense"
```

### 🎙️ Terminal 3 : Reconnaissance Vocale (SRA5)
Capture la voix depuis le microphone et traduit les commandes selon la grammaire XML.
```cmd
.\sra5.exe -g multimodal.grxml
```

### 🖥️ Terminal 4 : Application Principale (Tkinter & Fusion)
Lance l'interface graphique (palette + zone de dessin $N$-Dollar) et la machine à états de fusion multimodale.
```cmd
.\mon_env\Scripts\python.exe app.py
```

---

## 🎯 Guide d'Utilisation

Une fois les 4 terminaux actifs :

* **Créer une forme** :
  1. Prononcez *"Créer"* dans le micro (capture dans le Terminal 3).
  2. Tracez une forme (*cercle*, *rectangle*, *triangle*, *losange*) dans le cadre de dessin noir en bas de l'IHM.
  3. Cliquez à l'endroit désiré sur la palette bleue en haut.

* **Déplacer une forme** :
  1. Prononcez *"Déplacer"*.
  2. Cliquez sur l'objet à déplacer sur la palette.
  3. Cliquez sur le nouvel emplacement cible.

* **Supprimer une forme** :
  1. Prononcez *"Supprimer"*.
  2. Cliquez sur l'objet à retirer de la palette.