"""Ejecuta todo el pipeline bronze -> silver -> gold en orden. Uso (desde la raíz del repo):
    .venv/bin/python -I dataReal/scripts/ejecutar_pipeline.py
"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for s in sorted(AQUI.glob("pipeline_*.py")):
    print(f"\n######## {s.name}")
    r = subprocess.run([sys.executable, "-I", str(s)])
    if r.returncode:
        sys.exit(f"falló {s.name}")
print("\nListo: dataReal/silver y dataReal/gold regenerados.")
