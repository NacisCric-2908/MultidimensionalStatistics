"""Perfil de las tablas gold: tamaño, faltantes y estadísticos básicos por variable numérica.

Sirve para estudiar la data antes del informe en R y deja constancia en gold/perfil_variables.csv.
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_06_perfil.py
"""
from pathlib import Path

import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
filas = []
for f in sorted((RAIZ / "gold").glob("*_gold.csv")):
    d = pd.read_csv(f)
    for c in d.select_dtypes("number").columns:
        x = d[c].dropna()
        filas.append(dict(tabla=f.stem, variable=c, n=len(x), faltantes=int(d[c].isna().sum()), media=x.mean(), mediana=x.median(),
                          desv=x.std(), minimo=x.min(), maximo=x.max(), asimetria=stats.skew(x), cv=x.std() / x.mean() if x.mean() else None))
p = pd.DataFrame(filas)
p.to_csv(RAIZ / "gold/perfil_variables.csv", index=False)
pd.set_option("display.width", 220, "display.float_format", "{:,.2f}".format)
print(p.to_string(index=False))
