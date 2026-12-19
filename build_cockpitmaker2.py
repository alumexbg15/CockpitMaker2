"""Compila CockpitMaker2.exe portátil desde este directorio."""
import subprocess
import sys

res = subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "cockpitmaker2.spec"])
sys.exit(res.returncode)
