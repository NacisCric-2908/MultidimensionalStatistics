"""Gold: matrices por cliente de INDIA para el análisis en R (una fila = un cliente real).

  gold/india_cibil_gold.csv   51 336 clientes de un banco indio con su buró CIBIL. Nombres en español:
      perfil      id, edad, sexo, estado_civil, educacion, grupo_educacion, ingreso_mensual (₹; NA si la fuente dice menos de ₹1 000),
                  meses_empleo (truncado a (edad − 14) × 12)
      riesgo      score (Credit_Score del buró), clase (Approved_Flag del banco: P1 = mejor … P4 = peor)
      cuentas     lineas_total, lineas_activas, lineas_cerradas, abiertas_12m, cerradas_12m, lineas_garantizadas,
                  lineas_sin_garantia, tarjetas, prestamos_personales, linea_antigua_meses, linea_nueva_meses
      pagos       pagos_al_dia (cuentas en estado estándar), pagos_perdidos, veces_moroso, moras_12m, veces_30dpd,
                  veces_60dpd, atraso_max_dias
      consultas   consultas_total, consultas_3m, consultas_12m, consultas_tarjeta, consultas_personal
      tarjeta     tiene_tarjeta, uso_tarjeta (saldo / cupo; NA si no tiene o no hay dato)
      derivadas   alguna_vez_30dpd (veces_30dpd > 0), clase_riesgo (P3 o P4)
  gold/india_ltfs_gold.csv    233 154 préstamos de vehículo de L&T Finance (2018) con la mora observada:
      id, mora, monto, costo_vehiculo, ltv, edad, empleo, estado; score (NA si no hay puntaje), banda (A–M o
      'sin puntaje'), sin_historia; cuentas, activas, vencidas, saldo, sancionado, cuota (primarias + secundarias),
      nuevas_6m, morosas_6m, antiguedad_media_meses, historia_credito_meses, consultas, documentos presentados.
  gold/india_amexpert_gold.csv  32 820 clientes de tarjeta de un banco indio (AmExpert decipHER), promedios de abr–jun:
      id, edad, sexo, tipo_cuenta, region, cupo; gasto_tc, trx_tc, ticket_tc (gasto / transacciones), uso_cupo
      (gasto_tc / cupo); gasto_td, trx_td, tiene_td (tarjeta débito); abonos, cargos, n_abonos, n_cargos,
      abono_maximo (movimientos de la cuenta); cuota_emi, prestamo_personal, prestamo_vehiculo, consulta_prestamo,
      invierte; gasto_tc_siguiente (promedio de los 3 meses siguientes, la variable objetivo del concurso).
  gold/india_transacciones_gold.csv  transacciones de un banco indio (2016): edad, sexo, ciudad, saldo, monto, hora.
No se borran atípicos: se estudian en el informe (Mahalanobis).
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_05b_gold_clientes.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
(RAIZ / "gold").mkdir(exist_ok=True)

# ---- Banco indio + CIBIL ----------------------------------------------------------------------------------------
c = pd.read_csv(RAIZ / "silver/india_cibil_clientes.csv")
grupo_ed = {"SSC": "secundaria", "12TH": "secundaria", "UNDER GRADUATE": "universidad", "GRADUATE": "universidad",
            "POST-GRADUATE": "posgrado", "PROFESSIONAL": "posgrado", "OTHERS": "otros"}
g = pd.DataFrame({
    "id": c.PROSPECTID,
    "edad": c.AGE,
    "sexo": c.GENDER.map({"M": "hombre", "F": "mujer"}),
    "estado_civil": c.MARITALSTATUS.map({"Married": "casado", "Single": "soltero"}),
    "educacion": c.EDUCATION,
    "grupo_educacion": c.EDUCATION.map(grupo_ed),
    "ingreso_mensual": c.NETMONTHLYINCOME.where(c.NETMONTHLYINCOME >= 1000),
    "meses_empleo": np.minimum(c.Time_With_Curr_Empr, (c.AGE - 14) * 12),
    "score": c.Credit_Score,
    "clase": c.Approved_Flag,
    "lineas_total": c.Total_TL,
    "lineas_activas": c.Tot_Active_TL,
    "lineas_cerradas": c.Tot_Closed_TL,
    "abiertas_12m": c.Total_TL_opened_L12M,
    "cerradas_12m": c.Tot_TL_closed_L12M,
    "lineas_garantizadas": c.Secured_TL,
    "lineas_sin_garantia": c.Unsecured_TL,
    "tarjetas": c.CC_TL,
    "prestamos_personales": c.PL_TL,
    "linea_antigua_meses": c.Age_Oldest_TL,
    "linea_nueva_meses": c.Age_Newest_TL,
    "pagos_al_dia": c.num_std,
    "pagos_perdidos": c.Tot_Missed_Pmnt,
    "veces_moroso": c.num_times_delinquent,
    "moras_12m": c.num_deliq_12mts,
    "veces_30dpd": c.num_times_30p_dpd,
    "veces_60dpd": c.num_times_60p_dpd,
    "atraso_max_dias": c.max_delinquency_level.fillna(0),
    "consultas_total": c.tot_enq,
    "consultas_3m": c.enq_L3m,
    "consultas_12m": c.enq_L12m,
    "consultas_tarjeta": c.CC_enq,
    "consultas_personal": c.PL_enq,
    "tiene_tarjeta": c.CC_Flag,
    "uso_tarjeta": c.CC_utilization,
})
g["alguna_vez_30dpd"] = (g.veces_30dpd > 0).astype(int)
g["clase_riesgo"] = g.clase.isin(["P3", "P4"]).astype(int)
assert g.id.is_unique and len(g) == 51336
g.to_csv(RAIZ / "gold/india_cibil_gold.csv", index=False)

# ---- L&T vehículos -----------------------------------------------------------------------------------------------
l = pd.read_csv(RAIZ / "silver/india_ltfs_prestamos.csv")
desc = l["PERFORM_CNS.SCORE.DESCRIPTION"]
con_puntaje = desc.str.match(r"^[A-M]-")
h = pd.DataFrame({
    "id": l.UniqueID,
    "mora": l.loan_default,
    "monto": l.disbursed_amount,
    "costo_vehiculo": l.asset_cost,
    "ltv": l.ltv,
    "edad": l.edad,
    "empleo": l["Employment.Type"].map({"Salaried": "asalariado", "Self employed": "independiente"}).fillna("sin dato"),
    "estado": l.State_ID,
    "score": l["PERFORM_CNS.SCORE"].where(con_puntaje),
    "banda": np.where(con_puntaje, desc.str[0], "sin puntaje"),
    "sin_historia": (desc == "No Bureau History Available").astype(int),
    "cuentas": l["PRI.NO.OF.ACCTS"] + l["SEC.NO.OF.ACCTS"],
    "activas": l["PRI.ACTIVE.ACCTS"] + l["SEC.ACTIVE.ACCTS"],
    "vencidas": l["PRI.OVERDUE.ACCTS"] + l["SEC.OVERDUE.ACCTS"],
    "saldo": np.maximum(l["PRI.CURRENT.BALANCE"], 0) + np.maximum(l["SEC.CURRENT.BALANCE"], 0),
    "sancionado": l["PRI.SANCTIONED.AMOUNT"] + l["SEC.SANCTIONED.AMOUNT"],
    "cuota": l["PRIMARY.INSTAL.AMT"] + l["SEC.INSTAL.AMT"],
    "nuevas_6m": l["NEW.ACCTS.IN.LAST.SIX.MONTHS"],
    "morosas_6m": l["DELINQUENT.ACCTS.IN.LAST.SIX.MONTHS"],
    "antiguedad_media_meses": l.antiguedad_media_meses,
    "historia_credito_meses": l.historia_credito_meses,
    "consultas": l["NO.OF_INQUIRIES"],
    "doc_aadhar": l.Aadhar_flag, "doc_pan": l.PAN_flag, "doc_votante": l.VoterID_flag,
    "doc_licencia": l.Driving_flag, "doc_pasaporte": l.Passport_flag,
})
assert h.id.is_unique and len(h) == 233154
h.to_csv(RAIZ / "gold/india_ltfs_gold.csv", index=False)

# ---- AmExpert decipHER ---------------------------------------------------------------------------------------------
a = pd.read_csv(RAIZ / "silver/india_amexpert_clientes.csv")
mes = ["apr", "may", "jun"]
prom = lambda pref: a[[f"{pref}_{m}" for m in mes]].mean(axis=1)          # promedio de los meses con dato
gasto_tc = a[[f"cc_cons_{m}" for m in mes]].mean(axis=1)
trx_tc = prom("cc_count")
tiene_td = a[[f"dc_cons_{m}" for m in mes]].notna().any(axis=1)
k = pd.DataFrame({
    "id": a.id, "edad": a.age, "sexo": a.gender.map({"M": "hombre", "F": "mujer"}),
    "tipo_cuenta": a.account_type.map({"current": "corriente", "saving": "ahorros"}), "region": a.region_code,
    "cupo": a.card_lim, "gasto_tc": gasto_tc, "trx_tc": trx_tc,
    "ticket_tc": (gasto_tc / trx_tc).where(trx_tc > 0), "uso_cupo": gasto_tc / a.card_lim,
    "gasto_td": prom("dc_cons").where(tiene_td, 0), "trx_td": prom("dc_count").fillna(0).where(tiene_td, 0),
    "tiene_td": tiene_td.astype(int),
    "abonos": prom("credit_amount"), "cargos": prom("debit_amount"),
    "n_abonos": prom("credit_count"), "n_cargos": prom("debit_count"), "abono_maximo": prom("max_credit_amount"),
    "cuota_emi": a.emi_active, "prestamo_personal": a.personal_loan_active, "prestamo_vehiculo": a.vehicle_loan_active,
    "consulta_prestamo": a.loan_enq,
    "invierte": a[[f"investment_{i}" for i in range(1, 5)]].notna().any(axis=1).astype(int),
    "gasto_tc_siguiente": a.cc_cons,
})
assert k.id.is_unique and len(k) == 32820
k.to_csv(RAIZ / "gold/india_amexpert_gold.csv", index=False)

# ---- Transacciones (2016) ------------------------------------------------------------------------------------------
t = pd.read_csv(RAIZ / "silver/india_transacciones.csv")
x = t[["edad", "sexo", "ciudad", "saldo", "monto"]].copy()
x["sexo"] = x.sexo.map({"M": "hombre", "F": "mujer"})
x["hora"] = t.hora // 10000
x.to_csv(RAIZ / "gold/india_transacciones_gold.csv", index=False)

print(f"india_cibil_gold {g.shape}: clase riesgo {g.clase_riesgo.mean():.3f}, 30dpd alguna vez {g.alguna_vez_30dpd.mean():.3f}")
print(f"india_ltfs_gold  {h.shape}: mora {h.mora.mean():.3f}, con puntaje {h.score.notna().mean():.3f}")
print(f"india_amexpert_gold {k.shape}: gasto_tc mediano {k.gasto_tc.median():.0f}, cupo mediano {k.cupo.median():.0f}")
print(f"india_transacciones_gold {x.shape}")
