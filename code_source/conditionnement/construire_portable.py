"""Construit un exécutable Windows autonome qui embarque Python, Tk, Ivy et SRA5."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile


source = Path(__file__).resolve().parents[1]
repository = source.parent
parser = argparse.ArgumentParser()
parser.add_argument("--python-home", type=Path, default=Path(sys.base_prefix))
parser.add_argument(
    "--output",
    type=Path,
    default=repository / "executable_windows" / "PaletteMultimodale.exe",
    help="Chemin du fichier .exe généré (par défaut : executable_windows\\PaletteMultimodale.exe)",
)
args = parser.parse_args()

home = args.python_home.resolve()
output = args.output.resolve()
if output.exists() and output.is_dir():
    output = output / "PaletteMultimodale.exe"
output.parent.mkdir(parents=True, exist_ok=True)

required_runtime = [
    "python.exe",
    "pythonw.exe",
    "python3.dll",
    f"python{sys.version_info.major}{sys.version_info.minor}.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    "LICENSE.txt",
]
missing = [name for name in required_runtime if not (home / name).is_file()]
if missing:
    raise SystemExit(f"Runtime Python incomplet dans {home}: {', '.join(missing)}")
if not (home / "Lib").is_dir() or not (home / "DLLs").is_dir() or not (home / "tcl").is_dir():
    raise SystemExit("Le runtime Python doit inclure Lib, DLLs et tcl.")

payload_files = [
    "app.py",
    "ndollar.py",
    "gestures.pickle",
    "multimodal.grxml",
    "sra5.exe",
    "Ivy.dll",
]
missing = [name for name in payload_files if not (source / "TP_final" / name).is_file()]
if missing:
    raise SystemExit(f"Fichiers applicatifs manquants: {', '.join(missing)}")

windows = Path(os.environ.get("WINDIR", r"C:\Windows"))
framework = windows / "Microsoft.NET" / "Framework64" / "v4.0.30319"
compiler = framework / "csc.exe"
references = [
    framework / "System.IO.Compression.dll",
    framework / "System.IO.Compression.FileSystem.dll",
    framework / "System.Windows.Forms.dll",
]
if not compiler.is_file():
    raise SystemExit(f"Compilateur C# introuvable: {compiler}")
missing = [str(path) for path in references if not path.is_file()]
if missing:
    raise SystemExit("Assemblies .NET manquantes: " + ", ".join(missing))

with tempfile.TemporaryDirectory(prefix="palette-multimodale-") as temporary:
    work = Path(temporary)
    bundle = work / "bundle"
    runtime = bundle / "runtime"
    runtime.mkdir(parents=True)

    for name in required_runtime:
        shutil.copy2(home / name, runtime / name)

    ignored = shutil.ignore_patterns(
        "__pycache__", "*.pyc", "test", "tests", "site-packages",
        "ensurepip", "idlelib", "turtledemo", "venv",
    )
    shutil.copytree(home / "Lib", runtime / "Lib", dirs_exist_ok=True, ignore=ignored)
    shutil.copytree(
        home / "DLLs",
        runtime / "DLLs",
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("_test*", "_ctypes_test*"),
    )
    shutil.copytree(home / "tcl", runtime / "tcl", dirs_exist_ok=True)
    shutil.copytree(
        source / "dependances",
        runtime / "Lib" / "site-packages",
        dirs_exist_ok=True,
    )
    python_tag = f"{sys.version_info.major}{sys.version_info.minor}"
    (runtime / f"python{python_tag}._pth").write_text(
        "Lib\nDLLs\nLib/site-packages\n..\n",
        encoding="ascii",
    )

    for name in payload_files:
        shutil.copy2(source / "TP_final" / name, bundle / name)
    shutil.copy2(
        source / "conditionnement" / "verifier_runtime.py",
        bundle / "verifier_runtime.py",
    )

    payload = work / "Payload.zip"
    with zipfile.ZipFile(payload, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in bundle.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(bundle).as_posix())

    version = hashlib.sha256(payload.read_bytes()).hexdigest()
    launcher = (
        source / "conditionnement" / "PaletteMultimodale.cs"
    ).read_text(encoding="utf-8")
    if launcher.count("__PAYLOAD_VERSION__") != 1:
        raise SystemExit("Le marqueur de version du lanceur est absent ou ambigu.")
    launcher = launcher.replace("__PAYLOAD_VERSION__", version)
    launcher_file = work / "PaletteMultimodale.cs"
    launcher_file.write_text(launcher, encoding="utf-8")

    temporary_exe = work / output.name
    command = [
        str(compiler),
        "/nologo",
        "/target:winexe",
        "/platform:anycpu",
        "/out:" + str(temporary_exe),
        "/resource:" + str(payload) + ",Payload.zip",
    ]
    command.extend("/reference:" + str(reference) for reference in references)
    command.append(str(launcher_file))
    subprocess.run(command, check=True)
    os.replace(temporary_exe, output)

print(f"Exécutable autonome créé : {output}")
print(f"Taille : {output.stat().st_size / (1024 * 1024):.1f} Mo")
