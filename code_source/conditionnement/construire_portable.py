"""Construit un dossier Windows autonome depuis un CPython Windows avec Tk.

Usage : python construire_portable.py --python-home C:\\Python312 --output C:\\sortie
Le compilateur csc.exe de .NET Framework 4 est utilise pour le lanceur.
"""
from pathlib import Path
import argparse, shutil, subprocess, sys, os

p=argparse.ArgumentParser()
p.add_argument('--python-home', type=Path, default=Path(sys.base_prefix))
p.add_argument('--output', type=Path, required=True)
args=p.parse_args()
home=args.python_home.resolve()
out=args.output.resolve()
source=Path(__file__).resolve().parents[1]
out.mkdir(parents=True,exist_ok=True)
runtime=out/'runtime'
runtime.mkdir(exist_ok=True)
for name in ['python.exe','pythonw.exe','python3.dll','python312.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:
    shutil.copy2(home/name,runtime/name)
ignored=shutil.ignore_patterns('__pycache__','*.pyc','test','tests','site-packages','ensurepip','idlelib','turtledemo','venv')
shutil.copytree(home/'Lib',runtime/'Lib',dirs_exist_ok=True,ignore=ignored)
shutil.copytree(home/'DLLs',runtime/'DLLs',dirs_exist_ok=True,ignore=shutil.ignore_patterns('_test*','_ctypes_test*'))
shutil.copytree(home/'tcl',runtime/'tcl',dirs_exist_ok=True)
shutil.copytree(source/'dependances',runtime/'Lib'/'site-packages',dirs_exist_ok=True)
(runtime/'python312._pth').write_text('Lib\nDLLs\nLib/site-packages\n..\n',encoding='ascii')
for f in (source/'TP_final').iterdir():
    if f.is_file(): shutil.copy2(f,out/f.name)
shutil.copy2(Path(__file__).with_name('verifier_runtime.py'),out/'verifier_runtime.py')
compiler=Path(os.environ.get('WINDIR','C:\\Windows'))/'Microsoft.NET'/'Framework64'/'v4.0.30319'/'csc.exe'
subprocess.run([str(compiler),'/nologo','/target:exe','/platform:anycpu','/out:'+str(out/'PaletteMultimodale.exe'),str(Path(__file__).with_name('PaletteMultimodale.cs'))],check=True)
(out/'Lancer_monitoring.bat').write_text('@echo off\ncd /d "%~dp0"\n"PaletteMultimodale.exe" --probe\npause\n',encoding='ascii')
(out/'Lancer_reconnaissance_vocale.bat').write_text('@echo off\ncd /d "%~dp0"\n"sra5.exe" -b 127.255.255.255:2010 -g multimodal.grxml -p on\npause\n',encoding='ascii')
(out/'Lancer_synthese_optionnelle.bat').write_text('@echo off\ncd /d "%~dp0"\n"ppilot5.exe" -b 127.255.255.255:2010\npause\n',encoding='ascii')
print(out)
