"""Silver: RBI BSR-1 'Personal Credit Cards' (cuentas, cupo y saldo) por distrito x año, en rupias.

Bronze trae distrito x grupo poblacional x tipo de banco, con montos en ₹ crore (1 crore = 10 millones).
Se agrega a distrito x año, se pasa a rupias y se conservan las cuentas por tipo de banco y zona.
Aviso: los bancos registran muchas cuentas en la oficina que las administra, no en el domicilio del cliente
(Maharashtra concentra ~42 % de las cuentas por eso). Es un sesgo de la fuente, no un error de limpieza.
Salida: dataReal/silver/bsr_tarjetas_distrito_anio.csv
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_02_silver_rbi_bsr.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
b = pd.read_csv(RAIZ / "bronze/rbi_credit_scb/rbi_bsr_tarjetas_credito_personales.csv")
print("bronze:", b.shape, "| años", b.year.min(), "-", b.year.max())
print("filas con cuentas <= 0:", int((b.no_of_accounts <= 0).sum()), "| con cupo <= 0:", int((b.credit_limit <= 0).sum()),
      "| saldo > cupo:", int((b.amount_outstanding > b.credit_limit).sum()))
b = b[(b.no_of_accounts > 0) & (b.credit_limit > 0)].copy()
b["cupo_inr"] = b.credit_limit * 1e7
b["saldo_inr"] = b.amount_outstanding * 1e7
b["privado"] = b.bank_group.str.contains("Private")
b["publico"] = b.bank_group.str.contains("Public")
b["metropolitano"] = b.population_group.str.contains("Metropolitan")
b["urbano"] = b.population_group.isin(["Urban", "Metropolitan"])
for g, m in [("cuentas_privados", "privado"), ("cuentas_publicos", "publico"), ("cuentas_metro", "metropolitano"), ("cuentas_urbanas", "urbano")]:
    b[g] = b.no_of_accounts.where(b[m], 0)
agg = (b.groupby(["year", "state_name", "district_name"], as_index=False)
         .agg(region=("region", "first"), cuentas=("no_of_accounts", "sum"), cupo_inr=("cupo_inr", "sum"),
              saldo_inr=("saldo_inr", "sum"), cuentas_privados=("cuentas_privados", "sum"),
              cuentas_publicos=("cuentas_publicos", "sum"), cuentas_metro=("cuentas_metro", "sum"),
              cuentas_urbanas=("cuentas_urbanas", "sum")))
agg = agg.rename(columns={"year": "anio", "state_name": "estado", "district_name": "distrito"})
(RAIZ / "silver").mkdir(exist_ok=True)
agg.to_csv(RAIZ / "silver/bsr_tarjetas_distrito_anio.csv", index=False)
print("silver:", agg.shape, "| distritos 2023:", (agg.anio == 2023).sum())
print(agg[agg.anio == 2023][["cuentas", "cupo_inr", "saldo_inr"]].describe().round(0))
