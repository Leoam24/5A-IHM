"""Tests du code original, sans micro ni bus reseau.

L'AST charge les classes/fonctions metier sans executer le demarrage de Tkinter.
Les sorties Ivy et les widgets sont remplaces par des doubles observables.
"""
import ast
import collections
import contextlib
import io
import json
import math
from pathlib import Path
import pickle
import re
import sys
import time
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'TP_final'
sys.path.insert(0, str(SRC))
from ndollar import NDollarRecognizer, Point

class RestrictedUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ('ndollar', 'Point'):
            return Point
        raise pickle.UnpicklingError((module, name))

class Widget:
    def __init__(self):
        self.settings = {}
        self.items = {}
        self.next_id = 1
    def config(self, **kw): self.settings.update(kw)
    def _create(self, coords, kw):
        idx = self.next_id; self.next_id += 1
        self.items[idx] = {'coords': list(coords), 'tag': kw.get('tags'), 'options': kw}
        return idx
    def create_oval(self, *xy, **kw): return self._create(xy, kw)
    def create_rectangle(self, *xy, **kw): return self._create(xy, kw)
    def create_polygon(self, *xy, **kw): return self._create(xy, kw)
    def create_text(self, *xy, **kw): return self._create(xy, kw)
    def find_withtag(self, tag): return tuple(k for k,v in self.items.items() if v['tag'] == tag)
    def coords(self, idx): return self.items[idx]['coords']
    def move(self, tag, dx, dy):
        for idx in self.find_withtag(tag):
            self.items[idx]['coords'] = [v + (dx if i % 2 == 0 else dy) for i,v in enumerate(self.coords(idx))]
    def delete(self, tag):
        for idx in self.find_withtag(tag): del self.items[idx]

def load_core():
    tree = ast.parse((SRC/'app.py').read_text(encoding='utf-8'))
    names = {'FusionEngine', 'normaliser_texte', 'on_parole', 'on_geste', 'on_clic_pos', 'on_clic_select', 'creer_forme_visuelle', 'deplacer_forme_visuelle'}
    nodes = [n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names]
    nodes += [n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'COULEURS_MAP','TIMEOUT_MS'} for t in n.targets)]
    sent = []
    env = {'time':time, 'unicodedata':unicodedata, 're':re, 'IvySendMsg':sent.append, 'compteur_id':1, 'canvas_palette':Widget(), 'lbl_parole_info':Widget(), 'lbl_geste_info':Widget()}
    exec(compile(ast.Module(body=nodes,type_ignores=[]), str(SRC/'app.py'),'exec'),env)
    env['fusion'] = env['FusionEngine']()
    return env,sent

class Behaviour(unittest.TestCase):
    def setUp(self): self.e,self.sent = load_core()
    def call(self,name,*args):
        with contextlib.redirect_stdout(io.StringIO()): self.e[name](None,*args)
    def test_creation_complete(self):
        self.call('on_parole','créer rouge'); self.assertEqual(self.e['fusion'].etat,'S5')
        self.call('on_geste','cercle'); self.assertEqual(self.e['fusion'].etat,'S6')
        self.call('on_clic_pos',180,100)
        self.assertEqual(self.sent,['Palette:CreerForme cercle 180 100 rouge'])
        self.assertEqual(self.e['fusion'].etat,'S0')
    def test_geste_avant_parole(self):
        self.call('on_geste','triangle'); self.call('on_parole','créer bleu'); self.call('on_clic_pos',200,100)
        self.assertEqual(self.sent[-1],'Palette:CreerForme triangle 200 100 bleu')
    def test_couleurs_etendues(self):
        examples = {
            'orange': 'orange',
            'jaunes': 'jaune',
            'violette': 'violet',
            'rose': 'rose',
            'noire': 'noir',
            'blanche': 'blanc',
            'grise': 'gris',
            'marrons': 'marron',
            'turquoise': 'turquoise',
        }
        for spoken, canonical in examples.items():
            with self.subTest(color=spoken):
                self.e['fusion'].reset()
                self.call('on_parole', f'créer une forme {spoken}')
                self.assertEqual(self.e['fusion'].couleur, canonical)
                shape_id = self.e['canvas_palette'].next_id
                self.e['creer_forme_visuelle']('cercle',100,100,canonical)
                self.assertEqual(
                    self.e['canvas_palette'].items[shape_id]['options']['fill'],
                    self.e['COULEURS_MAP'][canonical],
                )
    def test_deplacement_selection_puis_position(self):
        self.call('on_parole','déplacer'); self.call('on_clic_select',1)
        self.assertEqual(self.e['fusion'].etat,'S8')
        self.call('on_clic_pos',350,120)
        self.assertEqual(self.sent[-1],'Palette:DeplacerForme id=1 x=350 y=120')
    def test_deplacement_position_puis_selection(self):
        self.call('on_parole','déplacer'); self.call('on_clic_pos',350,120)
        self.assertEqual(self.e['fusion'].etat,'S9')
        self.call('on_clic_select',1)
        self.assertEqual(self.sent[-1],'Palette:DeplacerForme id=1 x=350 y=120')
    def test_suppression_selection_avant_parole(self):
        self.e['creer_forme_visuelle']('cercle',100,100,'rouge')
        self.call('on_clic_select',1); self.call('on_parole','supprimer')
        self.assertEqual(self.sent[-1],'Palette:SupprimerForme id=1')
        self.assertFalse(self.e['canvas_palette'].items)
    def test_timeout_creation_position_defaut(self):
        self.call('on_parole','créer'); self.call('on_geste','rectangle')
        self.e['fusion'].verifier_et_executer(force_timeout=True)
        self.assertEqual(self.sent[-1],'Palette:CreerForme rectangle 250 120 defaut')
    def test_timeout_deplacement_sans_cible(self):
        self.call('on_parole','déplacer'); self.call('on_clic_pos',300,100)
        self.e['fusion'].verifier_et_executer(force_timeout=True)
        self.assertEqual(self.sent[-1],'Palette:Deplacer 300 100')
    def test_timeout_suppression_sans_cible(self):
        self.call('on_parole','supprimer'); self.e['fusion'].verifier_et_executer(force_timeout=True)
        self.assertEqual(self.sent[-1],'Palette:Supprimer')
    def test_delai_dix_secondes_non_relance(self):
        self.assertEqual(self.e['TIMEOUT_MS'],10000)
        self.call('on_geste','cercle'); t=self.e['fusion'].timestamp
        self.call('on_parole','créer'); self.assertEqual(t,self.e['fusion'].timestamp)
    def test_defaut_creation_sans_forme(self):
        self.call('on_parole','créer'); self.call('on_clic_pos',100,80)
        self.assertEqual(self.sent[-1],'Palette:CreerForme None 100 80 defaut')
        self.assertEqual(len(self.e['canvas_palette'].items),2)
    def test_defaut_geste_clic_sans_action(self):
        self.call('on_geste','cercle'); self.call('on_clic_pos',100,80)
        self.assertEqual(self.sent[-1],'Palette:CreerForme cercle 100 80 defaut')
    def test_defaut_ancrage_triangle(self):
        self.e['creer_forme_visuelle']('triangle',100,80,'bleu')
        self.e['deplacer_forme_visuelle'](1,300,120)
        shape,text=self.e['canvas_palette'].find_withtag('shape_1')
        self.assertEqual(self.e['canvas_palette'].coords(text),[300,145])
    def test_designation_seule_sans_effet(self):
        self.call('on_parole','ici')
        self.assertEqual(self.e['fusion'].timestamp,0)
        self.assertEqual(self.sent,[])
    def test_modele_sans_donnees(self):
        self.assertEqual(NDollarRecognizer().recognize([]),('Aucun',0.0))
    def test_reconnaissance_des_modeles_fournis(self):
        with (SRC/'gestures.pickle').open('rb') as f: data=RestrictedUnpickler(f).load()
        rec=NDollarRecognizer()
        for name,strokes in data: rec.add_template(name,strokes)
        for name,strokes in data:
            found,score=rec.recognize(strokes)
            self.assertEqual(found,name); self.assertGreater(score,0.40)

if __name__ == '__main__':
    unittest.main(verbosity=2)
