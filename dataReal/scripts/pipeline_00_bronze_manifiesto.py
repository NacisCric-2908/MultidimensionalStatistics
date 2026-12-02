"""Bronze: inventario (manifiesto) de las fuentes crudas. No modifica nada en bronze/.

Salida: dataReal/bronze/MANIFIESTO.csv  (fuente, archivo, bytes, sha256, filas y columnas si es CSV)
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_00_bronze_manifiesto.py
"""
import hashlib
from pathlib import Path

import pandas as pd

BRONZE = Path(__file__).resolve().parent.parent / "bronze"
filas = []
for f in sorted(BRONZE.rglob("*")):
    if not f.is_file() or f.name == "MANIFIESTO.csv" or f.suffix == ".txt":
        continue                                  # los .txt son texto extraído de los PDF (derivados)
    sha = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    n = c = None
    if f.suffix == ".csv":
        d = pd.read_csv(f, low_memory=False)
        n, c = d.shape
    filas.append({"fuente": f.relative_to(BRONZE).parts[0], "archivo": str(f.relative_to(BRONZE)),
                  "formato": f.suffix.lstrip("."), "bytes": f.stat().st_size, "sha256_16": sha,
                  "filas": n, "columnas": c})
m = pd.DataFrame(filas)
m.to_csv(BRONZE / "MANIFIESTO.csv", index=False)
print(m.drop(columns="archivo").groupby("fuente").agg(archivos=("formato", "size"), MB=("bytes", lambda s: s.sum() / 1e6)).round(1))
print(f"\n{len(m)} archivos -> {BRONZE / 'MANIFIESTO.csv'}")
