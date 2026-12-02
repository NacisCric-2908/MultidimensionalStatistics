"""Gold: matrices listas para el análisis multivariante en R (una fila = una unidad real de observación).

Como NO existe una base pública real de India a nivel de cliente, la "unidad" cambia según la fuente:
  gold/rbi_banco_mes_gold.csv   unidad = banco x mes (RBI, 2022-03 a 2026-03). Variables POR TARJETA, comparables con
                                las del sintético (gasto, transacciones, ticket, % online, avances en efectivo).
  gold/rbi_banco_gold.csv       unidad = banco (promedio ponderado de los últimos 12 meses).
  gold/bsr_distrito_2023_gold.csv  unidad = distrito (RBI BSR-1 2023). Cupo, saldo y utilización por cuenta.
  gold/findex_gold.csv          unidad = persona (Findex 2024, n = 3 000). Demografía y uso financiero.
Reglas de inclusión (documentadas para que el informe las cite):
  RBI: banco-mes con >= 50 000 tarjetas y al menos una transacción (con menos tarjetas los cocientes son ruido).
  BSR: distritos con >= 500 cuentas, cupo > 0 y saldo <= cupo.
Todas las razones son cociente de totales, nunca promedio de razones, igual que publica la fuente.
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_05_gold.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
(RAIZ / "gold").mkdir(exist_ok=True)
MIN_TARJETAS, MIN_CUENTAS = 50_000, 500


def razones_rbi(d):
    o = pd.DataFrame(index=d.index)
    o["gasto_por_tarjeta"] = d.tx_total_inr / d.tarjetas_credito
    o["tx_por_tarjeta"] = d.tx_total_n / d.tarjetas_credito
    o["ticket"] = d.tx_total_inr / d.tx_total_n
    o["pct_online"] = 100 * d.tx_online_inr / d.tx_total_inr
    o["retiros_atm_por_100_tarjetas"] = 100 * d.atm_n / d.tarjetas_credito
    o["avance_por_tarjeta"] = d.atm_inr / d.tarjetas_credito
    return o


# ---- RBI banco x mes -------------------------------------------------------------------------------------------
s = pd.read_csv(RAIZ / "silver/rbi_tarjetas_banco_mes.csv", parse_dates=["fecha"])
s = s[s.emite_tarjetas.astype(bool) & (s.tarjetas_credito >= MIN_TARJETAS) & (s.tx_total_n > 0) & (s.tx_total_inr > 0)].copy()
g = pd.concat([s[["fecha", "categoria_banco", "banco", "tarjetas_credito"]], razones_rbi(s)], axis=1)
g["tarjetas_millones"] = g.tarjetas_credito / 1e6
g["log10_tarjetas"] = np.log10(g.tarjetas_credito)
g = g.drop(columns="tarjetas_credito")
g.to_csv(RAIZ / "gold/rbi_banco_mes_gold.csv", index=False)
print("rbi_banco_mes_gold:", g.shape, "| bancos", g.banco.nunique(), "| meses", g.fecha.nunique(), "| nulos", int(g.isna().sum().sum()))

# ---- RBI banco (últimos 12 meses, cociente de totales) --------------------------------------------------------
ult = s[s.fecha >= s.fecha.max() - pd.DateOffset(months=11)]
sumas = ult.groupby(["banco", "categoria_banco"], as_index=False)[
    ["tarjetas_credito", "tx_total_n", "tx_total_inr", "tx_online_inr", "atm_n", "atm_inr"]].sum()
meses = ult.groupby(["banco", "categoria_banco"]).size().reset_index(name="meses")
sumas = sumas.merge(meses)
sumas = sumas[sumas.meses >= 6].copy()                # al menos medio año de datos en la ventana
prom = ult.groupby(["banco", "categoria_banco"], as_index=False)["tarjetas_credito"].mean()
sumas["tarjetas_credito"] = sumas["tarjetas_credito"] / sumas["meses"]      # tarjetas promedio del mes
sumas["tx_total_n"] /= sumas["meses"]; sumas["tx_total_inr"] /= sumas["meses"]
sumas["tx_online_inr"] /= sumas["meses"]; sumas["atm_n"] /= sumas["meses"]; sumas["atm_inr"] /= sumas["meses"]
gb = pd.concat([sumas[["banco", "categoria_banco", "meses"]], razones_rbi(sumas)], axis=1)
gb["tarjetas_millones"] = sumas.tarjetas_credito / 1e6
gb.to_csv(RAIZ / "gold/rbi_banco_gold.csv", index=False)
print("rbi_banco_gold:", gb.shape)

# ---- BSR distrito 2023 ------------------------------------------------------------------------------------------
b = pd.read_csv(RAIZ / "silver/bsr_tarjetas_distrito_anio.csv")
b = b[(b.anio == 2023) & (b.cuentas >= MIN_CUENTAS) & (b.cupo_inr > 0) & (b.saldo_inr <= b.cupo_inr)].copy()
o = pd.DataFrame({"estado": b.estado, "distrito": b.distrito, "region": b.region, "cuentas": b.cuentas})
o["log10_cuentas"] = np.log10(b.cuentas)
o["cupo_por_cuenta"] = b.cupo_inr / b.cuentas
o["saldo_por_cuenta"] = b.saldo_inr / b.cuentas
o["utilizacion"] = b.saldo_inr / b.cupo_inr
o["pct_cuentas_privados"] = 100 * b.cuentas_privados / b.cuentas
o["pct_cuentas_metro"] = 100 * b.cuentas_metro / b.cuentas
o["pct_cuentas_urbanas"] = 100 * b.cuentas_urbanas / b.cuentas
o.to_csv(RAIZ / "gold/bsr_distrito_2023_gold.csv", index=False)
print("bsr_distrito_2023_gold:", o.shape, "| nulos", int(o.isna().sum().sum()))

# ---- Findex personas --------------------------------------------------------------------------------------------
fx = pd.read_csv(RAIZ / "silver/findex_individuos.csv")
fx.to_csv(RAIZ / "gold/findex_gold.csv", index=False)
print("findex_gold:", fx.shape)
