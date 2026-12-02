"""Gold: matrices por cliente para el análisis en R (una fila = un cliente real).

  gold/taiwan_gold.csv      30 000 clientes. Columnas originales + variables derivadas de los 6 meses:
      saldo_medio        promedio de BILL_AMT1..6 (NT$)
      pago_medio         promedio de PAY_AMT1..6 (NT$)
      uso_cupo           saldo_medio (truncado en 0) / LIMIT_BAL
      proporcion_pagada  sum(PAY_AMT1..5) / sum(max(BILL_AMT2..6, 0)), tope 1. PAY_AMTk paga la factura del mes
                         anterior (BILL_AMT k+1). NA si no hubo nada que pagar.
      meses_atraso       número de meses (de 6) con PAY_k >= 1
      atraso_max         máximo de PAY_k (0 si nunca se atrasó)
      grupo_educacion    posgrado / universidad / secundaria / otros-sin dato (para la MANOVA)
  gold/ccgeneral_gold.csv   8 949 clientes (sale 1 sin cupo). Montos en promedio mensual (total / TENURE):
      compras_mes, tx_mes, avances_mes, tx_avance_mes, pagos_mes; ticket = PURCHASES / PURCHASES_TRX (NA si 0 tx);
      uso_cupo = BALANCE / CREDIT_LIMIT; pct_pago_total = PRC_FULL_PAYMENT.
No se borran atípicos: se estudian en el informe (Mahalanobis).
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_05b_gold_clientes.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
(RAIZ / "gold").mkdir(exist_ok=True)

t = pd.read_csv(RAIZ / "silver/taiwan_clientes.csv")
pay = [f"PAY_{k}" for k in range(1, 7)]
bill = [f"BILL_AMT{k}" for k in range(1, 7)]
pamt = [f"PAY_AMT{k}" for k in range(1, 7)]
t["saldo_medio"] = t[bill].mean(axis=1)
t["pago_medio"] = t[pamt].mean(axis=1)
t["uso_cupo"] = t.saldo_medio.clip(lower=0) / t.LIMIT_BAL
deuda = t[bill[1:]].clip(lower=0).sum(axis=1).to_numpy()
pagado = t[pamt[:5]].sum(axis=1).to_numpy()
t["proporcion_pagada"] = np.where(deuda > 0, np.minimum(1, pagado / np.where(deuda > 0, deuda, 1)), np.nan)
t["meses_atraso"] = (t[pay] >= 1).sum(axis=1)
t["atraso_max"] = t[pay].max(axis=1).clip(lower=0)
t["grupo_educacion"] = t.educacion.where(t.educacion.isin(["posgrado", "universidad", "secundaria"]), "otros-sin dato")
t.to_csv(RAIZ / "gold/taiwan_gold.csv", index=False)

c = pd.read_csv(RAIZ / "silver/ccgeneral_clientes.csv")
c = c[c.CREDIT_LIMIT.notna()].copy()
for nuevo, viejo in [("compras_mes", "PURCHASES"), ("tx_mes", "PURCHASES_TRX"), ("avances_mes", "CASH_ADVANCE"),
                     ("tx_avance_mes", "CASH_ADVANCE_TRX"), ("pagos_mes", "PAYMENTS")]:
    c[nuevo] = c[viejo] / c.TENURE
c["ticket"] = np.where(c.PURCHASES_TRX > 0, c.PURCHASES / c.PURCHASES_TRX.where(c.PURCHASES_TRX > 0, 1), np.nan)
c["uso_cupo"] = c.BALANCE / c.CREDIT_LIMIT
c["pct_pago_total"] = c.PRC_FULL_PAYMENT
c.to_csv(RAIZ / "gold/ccgeneral_gold.csv", index=False)

print(f"taiwan_gold: {t.shape}, mora = {t.mora.mean():.3f}, proporcion_pagada NA = {t.proporcion_pagada.isna().sum()}")
print(f"ccgeneral_gold: {c.shape}, ticket NA = {c.ticket.isna().sum()}")
