"""Silver: las dos bases reales A NIVEL DE CLIENTE, limpias, tipadas y con su bitácora de calidad.

Entradas (bronze, sin modificar):
  bronze/uci_default_taiwan/default_of_credit_card_clients.xls   30 000 clientes, Taiwán 2005, con mora observada
  bronze/kaggle_cc_general/CC_GENERAL.csv                        8 950 tarjetahabientes, 6 a 12 meses de uso
Salidas:
  silver/taiwan_clientes.csv      mismas columnas que la fuente, PAY_0 renombrada a PAY_1 (es septiembre, como
                                  BILL_AMT1 y PAY_AMT1) y la mora como `mora`; etiquetas de sexo, educación y estado civil
  silver/ccgeneral_clientes.csv   mismas columnas que la fuente
  silver/clientes_calidad.csv     una fila por problema encontrado: base, regla, filas afectadas, qué se hace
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


# ---- Taiwán ----------------------------------------------------------------------------------------------------
t = pd.read_excel(RAIZ / "bronze/uci_default_taiwan/default_of_credit_card_clients.xls", header=1)
t = t.rename(columns={"PAY_0": "PAY_1", "default payment next month": "mora"})
assert t.shape == (30000, 25) and t.ID.is_unique
t["sexo"] = t.SEX.map({1: "hombre", 2: "mujer"})
t["educacion"] = t.EDUCATION.map({1: "posgrado", 2: "universidad", 3: "secundaria", 4: "otros"}).fillna("sin dato")
t["estado_civil"] = t.MARRIAGE.map({1: "casado", 2: "soltero", 3: "otros"}).fillna("sin dato")
pay = [f"PAY_{k}" for k in range(1, 7)]
bill = [f"BILL_AMT{k}" for k in range(1, 7)]
pamt = [f"PAY_AMT{k}" for k in range(1, 7)]

anota("taiwan", "faltantes en cualquier columna", t.isna().any(axis=1).sum(), "ninguno")
anota("taiwan", "ID duplicado", t.ID.duplicated().sum(), "ninguno")
anota("taiwan", "EDUCATION con código no documentado (0, 5, 6)", t.EDUCATION.isin([0, 5, 6]).sum(),
      "se agrupa como 'sin dato'; queda fuera solo de la MANOVA por educación")
anota("taiwan", "MARRIAGE con código no documentado (0)", (t.MARRIAGE == 0).sum(), "se etiqueta 'sin dato'")
anota("taiwan", "PAY_k con códigos −2 o 0 (no están en la ficha)", t[pay].isin([-2, 0]).any(axis=1).sum(),
      "se leen como 'sin atraso' (−2 = sin consumo, 0 = pago mínimo / crédito rotativo, según la literatura)")
anota("taiwan", "algún saldo facturado negativo (saldo a favor del cliente)", (t[bill] < 0).any(axis=1).sum(),
      "real: el cliente pagó de más; para logaritmos el saldo se trunca en 0 (gold)")
anota("taiwan", "algún saldo facturado mayor que el cupo", (t[bill].max(axis=1) > t.LIMIT_BAL).sum(),
      "real (intereses y cargos pasan del cupo); se conserva")
anota("taiwan", "sin ningún saldo facturado en los 6 meses", (t[bill].abs().sum(axis=1) == 0).sum(),
      "tarjeta inactiva; la proporción pagada queda sin definir (NA)")
t.to_csv(RAIZ / "silver/taiwan_clientes.csv", index=False)

# ---- CC GENERAL --------------------------------------------------------------------------------------------------
c = pd.read_csv(RAIZ / "bronze/kaggle_cc_general/CC_GENERAL.csv")
assert c.shape == (8950, 18) and c.CUST_ID.is_unique
anota("ccgeneral", "CREDIT_LIMIT faltante", c.CREDIT_LIMIT.isna().sum(), "se excluye en gold (sin cupo no hay uso del cupo)")
anota("ccgeneral", "MINIMUM_PAYMENTS faltante", c.MINIMUM_PAYMENTS.isna().sum(), "la variable no se usa en el análisis")
anota("ccgeneral", "CASH_ADVANCE_FREQUENCY > 1 (una frecuencia no puede pasar de 1)", (c.CASH_ADVANCE_FREQUENCY > 1).sum(),
      "error de la fuente; la variable no se usa (se usa CASH_ADVANCE_TRX)")
anota("ccgeneral", "compras > 0 con 0 transacciones de compra", ((c.PURCHASES > 0) & (c.PURCHASES_TRX == 0)).sum(),
      "inconsistente; el ticket queda sin definir (NA)")
anota("ccgeneral", "ONEOFF + INSTALLMENTS distinto de PURCHASES (más de 1 dólar)",
      ((c.ONEOFF_PURCHASES + c.INSTALLMENTS_PURCHASES - c.PURCHASES).abs() > 1).sum(),
      "se usa PURCHASES (total)")
anota("ccgeneral", "TENURE < 12 meses", (c.TENURE < 12).sum(), "los montos se pasan a promedio mensual en gold")
c.to_csv(RAIZ / "silver/ccgeneral_clientes.csv", index=False)

q = pd.DataFrame(calidad)
q.to_csv(RAIZ / "silver/clientes_calidad.csv", index=False)
pd.set_option("display.width", 200, "display.max_colwidth", 90)
print(q.to_string(index=False))
