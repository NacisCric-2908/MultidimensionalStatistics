"""Silver: las dos bases reales de INDIA a nivel de cliente, limpias, tipadas y con su bitácora de calidad.

Entradas (bronze, sin modificar):
  bronze/india_cibil_banco/Internal_Bank_Dataset.xlsx   51 336 clientes de un banco indio: líneas de crédito
  bronze/india_cibil_banco/External_Cibil_Dataset.xlsx  los mismos clientes en el buró TransUnion CIBIL
  bronze/india_ltfs_vehiculos/train.csv                 233 154 préstamos de L&T Finance (2018), con mora observada
  bronze/india_amexpert_decipher/train.csv              32 820 clientes de tarjeta de un banco indio (abr–jun): gasto,
                                                        transacciones, cupo, movimientos de la cuenta
  bronze/india_banco_transacciones/bank_transactions.csv  1 048 567 transacciones de un banco indio (ago–oct 2016)
Salidas:
  silver/india_cibil_clientes.csv  las dos tablas unidas por PROSPECTID; el centinela -99999 pasa a vacío (NA)
  silver/india_ltfs_prestamos.csv  fechas leídas, edad al desembolso, antigüedades "Xyrs Ymon" pasadas a meses
  silver/india_amexpert_clientes.csv  columnas en español; edades imposibles y cupos 0 pasan a vacío
  silver/india_transacciones.csv      fechas leídas, siglo corregido, fecha de nacimiento de relleno (1800) a vacío
  silver/clientes_calidad.csv      una fila por problema encontrado: base, regla, filas afectadas, qué se hace
En silver NO se borra ninguna fila: los problemas se cuentan y se marcan; la decisión se toma en gold.
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_03b_silver_clientes.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
(RAIZ / "silver").mkdir(exist_ok=True)
calidad = []


def anota(base, regla, n, accion):
    calidad.append(dict(base=base, regla=regla, filas=int(n), accion=accion))


# ---- Banco indio + CIBIL -------------------------------------------------------------------------------------
B = RAIZ / "bronze/india_cibil_banco"
interno = pd.read_excel(B / "Internal_Bank_Dataset.xlsx")
buro = pd.read_excel(B / "External_Cibil_Dataset.xlsx")
assert interno.shape == (51336, 26) and buro.shape == (51336, 62)
assert interno.PROSPECTID.is_unique and buro.PROSPECTID.is_unique
c = interno.merge(buro, on="PROSPECTID", how="inner", validate="one_to_one")
assert len(c) == 51336

centinela = (c == -99999)
anota("cibil", "celdas con el centinela -99999 (no aplica o sin dato)", centinela.any(axis=1).sum(),
      "se pasan a vacío (NA); casi todas son 'no aplica' (p. ej. uso de tarjeta de quien no tiene tarjeta)")
c = c.mask(centinela)
anota("cibil", "PROSPECTID duplicado", c.PROSPECTID.duplicated().sum(), "ninguno")
enq = ["tot_enq", "CC_enq", "CC_enq_L6m", "CC_enq_L12m", "PL_enq", "PL_enq_L6m", "PL_enq_L12m",
       "enq_L12m", "enq_L6m", "enq_L3m"]
sin_consultas = c.tot_enq.isna()
anota("cibil", "consultas de crédito vacías (nunca vale 0 en la fuente)", sin_consultas.sum(),
      "se leen como 0 consultas (tot_enq nunca es 0 y estas filas no tienen fecha de última consulta)")
c.loc[sin_consultas, enq] = 0
c["sin_consultas_registradas"] = sin_consultas.astype(int)
anota("cibil", "ingreso neto mensual igual a 0", (c.NETMONTHLYINCOME == 0).sum(),
      "dato faltante disfrazado; en gold el ingreso queda NA para esos clientes")
anota("cibil", "ingreso neto mensual entre ₹1 y ₹999 (casi todos de 1 a 50: probablemente en miles)",
      ((c.NETMONTHLYINCOME > 0) & (c.NETMONTHLYINCOME < 1000)).sum(),
      "no se adivina la unidad; en gold el ingreso queda NA para esos clientes")
anota("cibil", "meses en el empleo actual mayores que (edad − 14) × 12", (c.Time_With_Curr_Empr > (c.AGE - 14) * 12).sum(),
      "imposible; en gold se trunca a (edad − 14) × 12")
anota("cibil", "línea de crédito más antigua mayor que (edad − 18) × 12 meses", (c.Age_Oldest_TL > (c.AGE - 18) * 12).sum(),
      "dudoso (líneas de un co-deudor o error de fecha); se conserva")
anota("cibil", "saldo actual mayor que el monto sancionado (pct_currentBal_all_TL > 1)", (c.pct_currentBal_all_TL > 1).sum(),
      "real (intereses y cargos); la variable no entra a la ficha")
anota("cibil", "uso de la tarjeta mayor que 1 (sobre el cupo)", (c.CC_utilization > 1).sum(), "se conserva")
anota("cibil", "tiene tarjeta (CC_Flag = 1) pero sin dato de uso", ((c.CC_Flag == 1) & c.CC_utilization.isna()).sum(),
      "se deja NA; el uso de la tarjeta solo se analiza entre quienes lo tienen")
c.to_csv(RAIZ / "silver/india_cibil_clientes.csv", index=False)

# ---- L&T vehículos ---------------------------------------------------------------------------------------------
l = pd.read_csv(RAIZ / "bronze/india_ltfs_vehiculos/train.csv")
assert l.shape == (233154, 41) and l.UniqueID.is_unique
nac = pd.to_datetime(l["Date.of.Birth"], format="%d-%m-%y")
nac = nac.where(nac.dt.year <= 2000, nac - pd.DateOffset(years=100))       # '84' es 1984, no 2084
desembolso = pd.to_datetime(l.DisbursalDate, format="%d-%m-%y")
l["edad"] = ((desembolso - nac).dt.days / 365.25).round(1)


def a_meses(s):
    p = s.str.extract(r"(\d+)yrs (\d+)mon").astype(int)
    return p[0] * 12 + p[1]


l["antiguedad_media_meses"] = a_meses(l["AVERAGE.ACCT.AGE"])
l["historia_credito_meses"] = a_meses(l["CREDIT.HISTORY.LENGTH"])
anota("ltfs", "UniqueID duplicado", l.UniqueID.duplicated().sum(), "ninguno")
anota("ltfs", "tipo de empleo vacío", l["Employment.Type"].isna().sum(), "se etiqueta 'sin dato'")
anota("ltfs", "sin historia en el buró (puntaje 0)", (l["PERFORM_CNS.SCORE"] == 0).sum(),
      "puntaje NA en gold y marca 'sin_historia'; no es un puntaje bajo")
anota("ltfs", "edad al desembolso menor de 18 años", (l.edad < 18).sum(), "se conserva y se marca")
anota("ltfs", "saldo actual negativo en cuentas primarias", (l["PRI.CURRENT.BALANCE"] < 0).sum(),
      "real (saldo a favor); se trunca en 0 para logaritmos")
anota("ltfs", "monto desembolsado mayor que el costo del vehículo", (l.disbursed_amount > l.asset_cost).sum(),
      "se conserva (incluye seguro y cargos)")
l.to_csv(RAIZ / "silver/india_ltfs_prestamos.csv", index=False)

# ---- AmExpert decipHER: clientes de tarjeta de un banco indio ----------------------------------------------------
a = pd.read_csv(RAIZ / "bronze/india_amexpert_decipher/train.csv")
assert a.id.is_unique
anota("amexpert", "edad mayor de 90 años (hasta 224)", (a.age > 90).sum(), "edad a vacío")
a.loc[a.age > 90, "age"] = np.nan
anota("amexpert", "cupo vacío, 0 o ₹1 (marcador)", (a.card_lim.isna() | (a.card_lim <= 1)).sum(), "cupo a vacío")
a.loc[a.card_lim <= 1, "card_lim"] = np.nan
for m in ["apr", "may", "jun"]:
    anota("amexpert", f"gasto con tarjeta de crédito en {m} sin número de transacciones",
          ((a[f"cc_cons_{m}"] > 0) & a[f"cc_count_{m}"].isna()).sum(), "el número queda vacío (no se inventa)")
anota("amexpert", "gasto de algún mes mayor que el cupo",
      (a[["cc_cons_apr", "cc_cons_may", "cc_cons_jun"]].max(axis=1) > a.card_lim).sum(),
      "se conserva (sobrecupo o varias tarjetas)")
anota("amexpert", "inversión en seguros generales negativa", (a.investment_4 < 0).sum(), "se conserva (no se usa)")
for col in ["personal_loan_active", "vehicle_loan_active", "personal_loan_closed", "vehicle_loan_closed"]:
    a[col] = a[col].fillna(0).astype(int)
a["loan_enq"] = (a.loan_enq == "Y").astype(int)
a.to_csv(RAIZ / "silver/india_amexpert_clientes.csv", index=False)

# ---- Transacciones de un banco indio (2016) -----------------------------------------------------------------------
t = pd.read_csv(RAIZ / "bronze/india_banco_transacciones/bank_transactions.csv")
t.columns = ["id_transaccion", "id_cliente", "nacimiento", "sexo", "ciudad", "saldo", "fecha", "hora", "monto"]
assert t.id_transaccion.is_unique
anota("transacciones", "fecha de nacimiento de relleno 1/1/1800", (t.nacimiento == "1/1/1800").sum(), "edad a vacío")
nac = pd.to_datetime(t.nacimiento.where(t.nacimiento != "1/1/1800"), format="%d/%m/%y", errors="coerce")
fecha = pd.to_datetime(t.fecha, format="%d/%m/%y")
anota("transacciones", "año de nacimiento de 2 dígitos leído después de 2016", (nac.dt.year > 2016).sum(),
      "se le restan 100 años")
nac = nac.where(nac.dt.year <= 2016, nac - pd.DateOffset(years=100))
t["edad"] = ((fecha - nac).dt.days / 365.25).round(1)
anota("transacciones", "titular menor de 18 años", (t.edad < 18).sum(), "se conserva (cuentas de menores); se marca")
anota("transacciones", "sexo vacío o no válido ('T')", (~t.sexo.isin(["M", "F"])).sum(), "sexo a vacío")
t.loc[~t.sexo.isin(["M", "F"]), "sexo"] = np.nan
anota("transacciones", "saldo vacío", t.saldo.isna().sum(), "se conserva vacío")
anota("transacciones", "monto igual a 0", (t.monto == 0).sum(), "se conserva; fuera del ticket")
g = t.groupby("id_cliente")
anota("transacciones", "mismo CustomerID con distinta fecha de nacimiento", (g.nacimiento.nunique() > 1).sum(),
      "el ID no identifica a una persona: la unidad es la transacción")
t["fecha"] = fecha.dt.date
t.drop(columns="nacimiento").to_csv(RAIZ / "silver/india_transacciones.csv", index=False)

cal = pd.DataFrame(calidad)
cal.to_csv(RAIZ / "silver/clientes_calidad.csv", index=False)
print(cal.to_string(index=False))
print(f"\ncibil {c.shape} · ltfs {l.shape} · amexpert {a.shape} · transacciones {t.shape}")
