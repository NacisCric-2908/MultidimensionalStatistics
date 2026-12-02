"""Findex 2025 India, microdatos (n=3000): perfil ponderado de quienes tienen tarjeta de crédito.

Archivo: bronze/worldbank_findex_india/microdatos/Findex_Microdata_2025_updateIndia.csv
Metadata/codebook: worldbank_findex_india/microdatos/IND_2024_FINDEX_v02_M.json
Codificación (según el codebook): female 1=mujer, 2=hombre; fin10 1=sí tiene tarjeta de crédito;
fin22h 1=pagó todo el saldo; emp_in 1=en la fuerza laboral; inc_q 1..5 (quintil de ingreso del hogar).
OJO: solo ~177 tarjetahabientes -> los subgrupos tienen margen de error grande.

Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/analizar_findex_microdatos.py
"""
from pathlib import Path

import pandas as pd

D = Path(__file__).resolve().parent.parent / "bronze" / "worldbank_findex_india" / "microdatos"
d = pd.read_csv(D / "Findex_Microdata_2025_updateIndia.csv").copy()
d["sexo"] = d["female"].map({1: "Mujer", 2: "Hombre"})
d["edad_grupo"] = pd.cut(d["age"], [0, 30, 45, 120], labels=["<=30", "31-45", ">45"])
d["laboral"] = d["emp_in"].map({1: "En fuerza laboral", 2: "Fuera"})
d["tiene"] = d["fin10"].eq(1)
tc = d[d["tiene"]]
print(f"n total={len(d)} | n con tarjeta={len(tc)}")
print(f"Penetración ponderada: {d.loc[d.tiene, 'wgt'].sum() / d['wgt'].sum():.2%}")


def comp(col):
    return (tc.groupby(col, observed=True)["wgt"].sum() / tc["wgt"].sum()).round(3)


def pen(col):
    return d.groupby(col, observed=True).apply(
        lambda g: g.loc[g.tiene, "wgt"].sum() / g["wgt"].sum(), include_groups=False).round(3)


for c in ["sexo", "edad_grupo", "inc_q", "laboral"]:
    print(f"\nComposición de tarjetahabientes por {c}:\n{comp(c).to_string()}")
    print(f"Penetración (% con tarjeta) por {c}:\n{pen(c).to_string()}")
p = d["fin22h"].dropna()
print(f"\nPagó saldo completo (fin22h): {int((p == 1).sum())}/{len(p)} = {(p == 1).mean():.1%} (sin ponderar)")
