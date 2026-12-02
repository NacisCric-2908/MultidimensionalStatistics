"""Silver: RBI Bank-wise ATM/POS/Card Statistics (2022-03 en adelante), banco x mes, limpio y en rupias.

Problemas conocidos de la fuente (ver dataReal/README.md) y su corrección:
  1. Mayo-2025 viene duplicado (mismo banco y mes dos veces) -> se deja una fila.
  2. La fecha 2026-01-03 es una copia mal fechada de marzo-2026 -> se descarta (solo se aceptan días 01).
  3. En las columnas de retiro en ATM, los sufijos _val y _vol están invertidos: _val es el NÚMERO de retiros y
     _vol es el VALOR. Se renombran a atm_n y atm_inr.
  4. Los montos vienen en miles de rupias -> se pasan a rupias (x1000).
Salida: dataReal/silver/rbi_tarjetas_banco_mes.csv  y  silver/rbi_tarjetas_calidad.csv (bitácora de limpieza)
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_01_silver_rbi_tarjetas.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
crudo = pd.read_csv(RAIZ / "bronze/rbi_card_stats/bankwise_atm_pos_card_statistics_2022_onwards.csv", parse_dates=["date"])
log = [("filas_bronze", len(crudo))]

mal_fecha = crudo["date"].dt.day != 1
log.append(("filas_con_fecha_que_no_es_dia_1 (descartadas)", int(mal_fecha.sum())))
d = crudo[~mal_fecha].copy()
dup = d.duplicated(["date", "bank_name"], keep="first")
log.append(("filas_duplicadas_banco_mes (descartadas)", int(dup.sum())))
d = d[~dup].copy()

d = d.rename(columns={"cc_cash_withdraw_atm_val": "atm_n", "cc_cash_withdraw_atm_vol": "atm_inr",
                      "date": "fecha", "bank_category": "categoria_banco", "bank_name": "banco",
                      "credit_cards": "tarjetas_credito", "pos": "terminales_pos",
                      "cc_pay_trns_at_pos_vol": "tx_pos_n", "cc_pay_trns_at_pos_val": "tx_pos_inr",
                      "cc_pay_trns_online_vol": "tx_online_n", "cc_pay_trns_online_val": "tx_online_inr",
                      "cc_pay_trns_other_vol": "tx_otro_n", "cc_pay_trns_other_val": "tx_otro_inr"})
for c in ["tx_pos_inr", "tx_online_inr", "tx_otro_inr", "atm_inr"]:
    d[c] = d[c] * 1000.0
cols = ["fecha", "categoria_banco", "banco", "tarjetas_credito", "terminales_pos", "tx_pos_n", "tx_pos_inr",
        "tx_online_n", "tx_online_inr", "tx_otro_n", "tx_otro_inr", "atm_n", "atm_inr"]
d = d[cols].sort_values(["fecha", "banco"]).reset_index(drop=True)
d["tx_total_n"] = d[["tx_pos_n", "tx_online_n", "tx_otro_n"]].sum(axis=1, min_count=1)
d["tx_total_inr"] = d[["tx_pos_inr", "tx_online_inr", "tx_otro_inr"]].sum(axis=1, min_count=1)
d["emite_tarjetas"] = d["tarjetas_credito"].fillna(0) > 0

log += [("filas_silver", len(d)), ("bancos", d["banco"].nunique()), ("meses", d["fecha"].nunique()),
        ("fecha_min", d["fecha"].min().date()), ("fecha_max", d["fecha"].max().date()),
        ("bancos_que_emiten_tarjetas_alguna_vez", d.loc[d.emite_tarjetas, "banco"].nunique()),
        ("celdas_vacias_en_columnas_de_tarjeta", int(d[cols[3:]].isna().sum().sum()))]
# Coherencia: el ticket POS nacional del último año debe rondar los 3 000 INR (Worldline 1H25: 3 031)
u = d[d["fecha"] >= d["fecha"].max() - pd.DateOffset(months=11)]
log.append(("ticket_POS_nacional_ultimos_12m_INR", round(u["tx_pos_inr"].sum() / u["tx_pos_n"].sum(), 0)))

(RAIZ / "silver").mkdir(exist_ok=True)
d.assign(emite_tarjetas=d["emite_tarjetas"].astype(int)).to_csv(RAIZ / "silver/rbi_tarjetas_banco_mes.csv", index=False)  # 0/1 para que R lo lea
pd.DataFrame(log, columns=["control", "valor"]).to_csv(RAIZ / "silver/rbi_tarjetas_calidad.csv", index=False)
print(pd.DataFrame(log, columns=["control", "valor"]).to_string(index=False))
