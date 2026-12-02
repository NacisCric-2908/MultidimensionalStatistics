"""Silver: cifras de referencia publicadas en PDF (SBI Card, CRIF High Mark, TransUnion CIBIL, Worldline) y Findex agregado.

Estas fuentes solo publican agregados dentro de gráficos y tablas de PDF; no hay archivo de datos. Las cifras se
transcriben aquí UNA vez, con su página, para que el informe en R las lea de un CSV y no de números pegados en el
código. El texto extraído de cada PDF (.txt junto al PDF en bronze/) sirve para verificarlas a mano.
Salida: dataReal/silver/benchmarks_externos.csv
  columnas: fuente, documento, pagina, indicador, categoria, valor, unidad, periodo, estado
  estado = 'transcrito del PDF (verificar en la página)' | 'calculado de datos'
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_04_silver_benchmarks.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
T = "transcrito del PDF (verificar en la página)"
SBI26, SBI25 = "SBI-Card-Investor-Presentation-April-2026.pdf", "Investor_Presentation-Q4-FY25.pdf"
CMI = "cmi-report-june-2025.pdf"
f = []


def add(fuente, doc, pag, ind, cat, val, uni, per, est=T):
    f.append(dict(fuente=fuente, documento=doc, pagina=pag, indicador=ind, categoria=cat, valor=val, unidad=uni, periodo=per, estado=est))


for c, v in [("<=30", 19), ("31-45", 55), (">45", 26)]:
    add("SBI Card", SBI26, 15, "edad_tarjetas_vigentes", c, v, "% de tarjetas", "mar-2026")
for c, v in [("<=30", 30), ("31-45", 50), (">45", 20)]:
    add("SBI Card", SBI26, 15, "edad_cuentas_nuevas", c, v, "% de cuentas nuevas", "Q4 FY26")
for c, v in [("Asalariados", 61), ("Independientes", 39)]:
    add("SBI Card", SBI25, 15, "ocupacion_cuentas_nuevas", c, v, "% de cuentas nuevas", "Q4 FY25")
for c, v in [("transactor", 46), ("revolver", 22), ("EMI", 32)]:
    add("SBI Card", SBI26, 8, "mezcla_saldo", c, v, "% del saldo", "Q4 FY26")
add("SBI Card", SBI26, 8, "saldo_por_tarjeta", "", 25564, "INR por tarjeta", "Q4 FY26")
add("SBI Card", SBI26, 4, "gnpa", "", 2.41, "% del saldo", "Q4 FY26")
# CIBIL Credit Market Indicator jun-2025, p.15: consumidores por tramo de riesgo (escala CreditVision 300-900)
for per, vals in [("mar-2023", (24, 23, 32, 15, 6)), ("mar-2024", (24, 21, 32, 17, 6)), ("mar-2025", (23, 22, 31, 18, 7))]:
    for c, v in zip(["Subprime (300-680)", "Near prime (681-730)", "Prime (731-770)", "Prime plus (771-790)", "Super prime (791-900)"], vals):
        add("TransUnion CIBIL", CMI, 15, "consumidores_por_tramo_score", c, v, "% de consumidores con crédito (suma 100-101 por redondeo)", per,
            "transcrito de un gráfico del PDF (verificar en la página)")
add("CRIF High Mark", "how-india-lends-feb-2026.pdf", 5, "saldo_total_tarjetas", "", 3.42, "lakh crore INR", "dic-2025")
add("CRIF High Mark", "how-india-lends-feb-2026.pdf", 5, "tarjetas_activas", "", 109, "millones", "dic-2025")
add("CRIF High Mark", "how-india-lends-feb-2026.pdf", "51-53", "PAR_31_90_tarjetas", "", 2.1, "% del saldo", "dic-2025")
add("Worldline India", "Worldline-India-Digital-Payment-Report-1H-2025.pdf", 20, "ticket_POS", "", 3031, "INR por transacción", "1H 2025")
add("Worldline India", "Worldline-India-Digital-Payment-Report-1H-2025.pdf", 20, "ticket_online", "", 5330, "INR por transacción", "1H 2025")

# Findex agregado (calculado del CSV agregado del Banco Mundial)
fx = pd.read_csv(RAIZ / "bronze/worldbank_findex_india/findex_india.csv")
fx = fx[(fx["group"] == "all") & (fx["year"] == 2024)].iloc[0]
add("Banco Mundial", "findex_india.csv", "", "adultos_con_tarjeta_credito", "", round(100 * fx["fin10"], 2), "% de adultos 15+", "2024", "calculado de datos")
add("Banco Mundial", "findex_india.csv", "", "usuarios_que_pagan_saldo_completo", "", round(100 * fx["fin22h"] / fx["fin22g"], 1), "% de quienes usaron tarjeta", "2024", "calculado de datos")

out = pd.DataFrame(f)
(RAIZ / "silver").mkdir(exist_ok=True)
out.to_csv(RAIZ / "silver/benchmarks_externos.csv", index=False)
print(out.groupby(["fuente", "indicador"]).size().to_string())
print(out[out.fuente == "Banco Mundial"][["indicador", "valor"]].to_string(index=False))
