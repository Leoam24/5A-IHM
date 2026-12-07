"""Test Tk/Ivy reel, fenetre masquee et microphone non utilise."""
import inspect, os, runpy, sys, tkinter as tk
from pathlib import Path

base = Path(__file__).resolve().parents[2] / 'executable_windows' / 'PaletteMultimodale'
if not base.exists():
    base = Path(__file__).resolve().parents[1] / 'TP_final'
os.chdir(base)
sys.path.insert(0,str(base))
original_init=tk.Tk.__init__
original_loop=tk.Tk.mainloop
result=[]
def hidden_init(self,*args,**kwargs):
    original_init(self,*args,**kwargs)
    self.withdraw()
def tested_loop(self,*args,**kwargs):
    app=inspect.currentframe().f_back.f_globals
    def check():
        try:
            app['on_parole'](None,'creer rouge')
            app['on_geste'](None,'cercle')
            app['on_clic_pos'](None,'180','100')
            canvas=app['canvas_palette']
            assert len(canvas.find_withtag('shape_1'))==2
            app['on_parole'](None,'deplacer')
            app['on_clic_select'](None,'1')
            app['on_clic_pos'](None,'350','120')
            shape=canvas.find_withtag('shape_1')[0]
            assert canvas.coords(shape)==[325.0,95.0,375.0,145.0]
            app['on_parole'](None,'supprimer')
            app['on_clic_select'](None,'1')
            assert not canvas.find_withtag('shape_1')
            assert app['fusion'].etat=='S0'
            result.append(True)
            print('TEST_INTERFACE_OK : creation, deplacement, suppression, retour S0 ; bus initialise.')
        finally:
            app['IvyStop']()
            self.destroy()
    self.after(100,check)
    original_loop(self,*args,**kwargs)
tk.Tk.__init__=hidden_init
tk.Tk.mainloop=tested_loop
runpy.run_path(str(base/'app.py'),run_name='__main__')
assert result==[True]
