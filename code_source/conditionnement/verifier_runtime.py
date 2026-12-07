"""Verification locale des composants inclus ; ne capture pas le microphone."""
import sys, pathlib, tkinter as tk, pickle
import ivy
from ivy.std_api import IvyInit, IvyStart, IvyStop
from ndollar import NDollarRecognizer, Point

root = tk.Tk()
root.withdraw()
root.update()
root.destroy()
with open('gestures.pickle', 'rb') as stream:
    data = pickle.load(stream)
recognizer = NDollarRecognizer()
for name, strokes in data:
    recognizer.add_template(name, strokes)
print('Python', sys.version.split()[0])
print('Ivy', ivy.__version__)
print('Tk', tk.TkVersion)
print('Modeles', len(recognizer.templates))
print('Composants locaux OK. Microphone et SRA5 non testes par cette commande.')
