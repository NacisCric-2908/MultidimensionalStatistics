"""Silver: Global Findex 2025, microdatos de India (3 000 adultos), decodificados y con etiquetas.

Codificación según el codebook (microdatos/IND_2024_FINDEX_v02_M.json): female 1=mujer 2=hombre;
inc_q 1..5 = quintil de ingreso del hogar; educ 1..3; urbanicity 1=rural 2=urbano; emp_in 1=en la fuerza laboral;
fin10/fin22g/fin22h/fin2 1=sí 2=no (3 = no sabe, 4 = rechazó; se tratan como faltante).
Salida: dataReal/silver/findex_individuos.csv   (una fila por encuestado; peso muestral en `peso`)
Uso (desde la raíz del repo): .venv/bin/python -I dataReal/scripts/pipeline_03_silver_findex.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
f = pd.read_csv(RAIZ / "bronze/worldbank_findex_india/microdatos/Findex_Microdata_2025_updateIndia.csv")


def si_no(s):
    return s.map({1: 1.0, 2: 0.0})        # 3/4 y vacíos -> NaN


s = pd.DataFrame({
    "id": np.arange(1, len(f) + 1),
    "peso": f["wgt"],
    "edad": f["age"],
    "sexo": f["female"].map({1: "Mujer", 2: "Hombre"}),
    "educacion": f["educ"].map({1: "Primaria o menos", 2: "Secundaria", 3: "Terciaria o más"}),
    "quintil_ingreso": f["inc_q"],
    "zona": f["urbanicity"].map({1: "Rural", 2: "Urbana"}),
    "fuerza_laboral": f["emp_in"].map({1: 1.0, 2: 0.0}),
    "tiene_cuenta": f["account"],
    "tiene_tarjeta_debito": si_no(f["fin2"]),
    "tiene_tarjeta_credito": si_no(f["fin10"]),
    "uso_tarjeta_credito": si_no(f["fin22g"]),
    "pago_saldo_completo": si_no(f["fin22h"]),
    "prestamo_banco": si_no(f["fin22a"]),
    "ahorro": f["saved"],
    "pago_digital_comercio": f["merchantpay_dig"],
    "compra_online": si_no(f["fin26b"]),
    "usa_internet": f["internet_use"],
    "tiene_celular": si_no(f["con1"]),
})
s["grupo_edad"] = pd.cut(s["edad"], [0, 30, 45, 200], labels=["<=30", "31-45", ">45"]).astype(str)
print("filas:", len(s), "| edad", s.edad.min(), "-", s.edad.max(), "| peso medio", round(s.peso.mean(), 3))
print("faltantes por columna:\n", s.isna().sum()[lambda x: x > 0].to_string())
print("tarjetahabientes (n sin ponderar):", int((s.tiene_tarjeta_credito == 1).sum()))
(RAIZ / "silver").mkdir(exist_ok=True)
s.to_csv(RAIZ / "silver/findex_individuos.csv", index=False)
