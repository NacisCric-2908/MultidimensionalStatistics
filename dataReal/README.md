# dataReal — datos reales para contrastar el dataset sintético

Fuentes reales y verificables para comparar contra `data/bronze/synthetic_credit_card_customer_behavior_dataset.csv`.
Hay dos tipos de fuente, **todas de India**:

1. **Clientes reales de India** (una fila por cliente; con ellas se repite el análisis del sintético en
   `Entrega/analisis_real_credit_card.Rmd`):
   - `bronze/india_cibil_banco/` — *Leading Indian Bank & CIBIL Real-World Dataset* (Kaggle). 51 336 clientes de un
     banco indio no identificado: tabla interna del banco + tabla del buró CIBIL (líneas, pagos, mora, consultas),
     ingreso en ₹, educación y la **clase de riesgo P1–P4** que el banco asignó (no es mora observada).
   - `bronze/india_ltfs_vehiculos/` — *L&T Vehicle Loan Default* (L&T Financial Services, hackathon 2019).
     233 154 préstamos de vehículos de dos ruedas (ago–oct 2018), con puntaje del buró y **mora observada**
     (no pagó la primera cuota). No es tarjeta: se usa para verificar con impago real.
   - `bronze/india_amexpert_decipher/` — *AmExpert decipHER 2021* (American Express + Analytics Vidhya). 32 820
     clientes de tarjeta de un banco indio: cupo, gasto y número de compras con tarjeta de crédito y débito
     (abr–jun), abonos y cargos de la cuenta, préstamos, EMI. Sin mora: sirve para la estructura del gasto.
   - `bronze/india_banco_transacciones/` — *Bank Customer Segmentation* (Kaggle). 1 048 567 transacciones de un
     banco indio (ago–oct 2016): edad, sexo, ciudad, saldo y monto. El ID de cliente no identifica a una persona.
   Cada `LEEME.md` explica el origen, por qué parece real y sus límites (banco y fecha no identificados en CIBIL).
2. **Agregados de India** (banco × mes, distrito, encuestas): para comparar **niveles** sin unidades
   (uso del cupo, pago total, morosidad).

Fecha de descarga: 16-nov-2026. Todos los scripts se corren desde la raíz del repo con el entorno del proyecto:

```bash
.venv/bin/python -I dataReal/scripts/<script>.py
```

(La primera vez se instalaron `pandas openpyxl xlrd pypdf requests` en `.venv`.)

---

## 0. Estructura: bronze → silver → gold

```
dataReal/
├── bronze/   fuentes crudas tal como se descargaron (CSV, PDF, JSON). No se editan. MANIFIESTO.csv = tamaño y sha256
├── silver/   tablas limpias, tipadas y en rupias + bitácora de calidad + cifras de PDF transcritas (benchmarks_externos.csv)
├── gold/     matrices de análisis (una fila por unidad real) + perfil_variables.csv
└── scripts/  pipeline_00 … pipeline_06 (+ ejecutar_pipeline.py) y los scripts de descarga/inspección
```

Todo se regenera con un solo comando (desde la raíz del repo):

```bash
.venv/bin/python -I dataReal/scripts/ejecutar_pipeline.py
```

| Script | Capa | Entrada → salida |
|---|---|---|
| `pipeline_00_bronze_manifiesto.py` | bronze | todo `bronze/` → `bronze/MANIFIESTO.csv` |
| `pipeline_01_silver_rbi_tarjetas.py` | silver | RBI tarjetas 2022+ → `silver/rbi_tarjetas_banco_mes.csv` + `rbi_tarjetas_calidad.csv` (quita duplicados y fechas mal puestas, corrige columnas de ATM invertidas, miles → rupias) |
| `pipeline_02_silver_rbi_bsr.py` | silver | RBI BSR → `silver/bsr_tarjetas_distrito_anio.csv` (distrito × año, rupias) |
| `pipeline_03b_silver_clientes.py` | silver | AmExpert decipHER → `silver/india_amexpert_clientes.csv` (edades > 90 y cupos 0/₹1 a vacío); transacciones 2016 → `silver/india_transacciones.csv` (siglo del año de nacimiento, fecha de relleno 1800 a vacío). CIBIL (une las dos tablas por `PROSPECTID`, el centinela −99999 pasa a vacío, consultas vacías → 0) → `silver/india_cibil_clientes.csv`; L&T (fechas de nacimiento con año de 2 dígitos, edad al desembolso, antigüedades «Xyrs Ymon» a meses) → `silver/india_ltfs_prestamos.csv`; bitácora `silver/clientes_calidad.csv` (ingresos de ₹0 a ₹999, meses de empleo imposibles, saldos sobre lo sancionado, sin historia en el buró…). No borra clientes |
| `pipeline_03_silver_findex.py` | silver | microdatos Findex → `silver/findex_individuos.csv` (decodificado según el codebook) |
| `pipeline_04_silver_benchmarks.py` | silver | cifras de SBI Card, CIBIL, CRIF y Worldline (transcritas con su página) + Findex agregado → `silver/benchmarks_externos.csv` |
| `pipeline_05_gold.py` | gold | silver → `gold/rbi_banco_mes_gold.csv` (1 340 banco-meses), `rbi_banco_gold.csv` (30 bancos), `bsr_distrito_2023_gold.csv` (669 distritos), `findex_gold.csv` (3 000 personas) |
| `pipeline_05b_gold_clientes.py` | gold | silver → `gold/india_amexpert_gold.csv` (32 820 × 24: cupo, gasto, compras y valor por compra promedio de abr–jun, movimientos de la cuenta), `gold/india_transacciones_gold.csv` (1 048 567 × 6), `gold/india_cibil_gold.csv` (51 336 × 37: edad, ingreso, líneas, pagos, mora, consultas, uso de la tarjeta, grupo de educación, `clase_riesgo` = P3–P4) y `gold/india_ltfs_gold.csv` (233 154 × 27: mora, monto, costo del vehículo, LTV, banda del buró, cuentas, consultas, documentos) |
| `pipeline_06_perfil.py` | gold | gold → `gold/perfil_variables.csv` (n, faltantes, media, asimetría… por variable) |

**Unidad de observación.** Cambia según la fuente:
cliente (banco indio con CIBIL, tarjetas AmExpert), préstamo (L&T), transacción (banco 2016), banco × mes (RBI), distrito (BSR) o persona (Findex, solo 177 tarjetahabientes). Las reglas de inclusión del gold
(≥ 50 000 tarjetas por banco-mes, ≥ 500 cuentas por distrito) están documentadas en `pipeline_05_gold.py`.
Las razones por tarjeta son siempre **cociente de totales**, nunca promedio de razones.

El análisis en R está en `../Entrega/analisis_real_credit_card.Rmd`: repite sobre los 51 336 clientes del banco indio
todo lo del informe sintético (Mahalanobis, PCA, factorial PCFA vs PF, MANOVA, tres casos), lo verifica con la mora
observada de L&T, prueba la estructura del gasto con AmExpert decipHER y compara niveles en rupias con el sintético y con los agregados de India. Lee solo `silver/` y `gold/`.
El informe anterior, hecho solo con agregados de India, quedó en `../Entrega/analisis_real_india_agregados.Rmd`.

> Las rutas de las secciones siguientes (`rbi_card_stats/`, `rbi_credit_scb/`, etc.) son ahora subcarpetas de `bronze/`.


---

## 1. Inventario y veredicto

| Carpeta | Fuente (institución) | Periodo | Nivel | Formato | Script de inspección | Veredicto |
|---|---|---|---|---|---|---|
| `rbi_card_stats/` | **RBI** — Bank-wise ATM/POS/Card Statistics (espejo de India Data Portal) | 2011-04 → 2026-03, mensual | Banco × mes | CSV | `inspeccionar_rbi_tarjetas.py` | ✅ **Se queda.** Es la mejor fuente para gasto, transacciones y ticket |
| `rbi_credit_scb/` | **RBI** — Basic Statistical Returns (BSR-1), rubro *Personal Credit Cards* | 2010 → 2023, anual | Distrito × grupo poblacional × tipo de banco | CSV (filtrado) | `inspeccionar_rbi_bsr_tarjetas.py` | ✅ **Se queda.** Es la única fuente con cupo y saldo reales |
| `sbi_card_investor_presentations/` | **SBI Card** (2.º emisor, ~19 % del mercado), presentaciones a inversionistas | Q4 FY25, Q4 FY26, Q1 FY27 | Emisor (cartera completa) | PDF (+ .txt extraído) | `inspeccionar_pdfs.py` | ✅ **Se queda.** Trae perfil de edad, ocupación, mezcla de saldo (transactor/revolver/EMI) y morosidad |
| `crif_highmark_reports/` | **CRIF High Mark** (buró de crédito) — *How India Lends*, *The Credit Goes to Her* | FY24 → dic-2025 | Mercado | PDF (+ .txt) | `inspeccionar_pdfs.py` | ✅ **Se queda.** Trae saldo total del mercado, cuentas activas y morosidad de tarjetas |
| `transunion_cibil_cmi/` | **TransUnion CIBIL** — Credit Market Indicator, junio 2025 | mar-23 → mar-25 | Mercado (población con crédito activo) | PDF (+ .txt) | — | ✅ **Se queda.** Distribución de consumidores por tramo de score (p.15). Descargado a mano (la web da 403 a scripts) |
| `worldline_digital_payments/` | **Worldline India** — Digital Payments Report 1H 2025 | ene-2024 → jun-2025 | Mercado | PDF (+ .txt) | `inspeccionar_pdfs.py` | ✅ **Se queda** (complemento): ticket POS y online, principales categorías de comercio |
| `worldbank_findex_india/` | **Banco Mundial** — Global Findex 2025 (encuesta) | 2011, 2014, 2017, 2021, 2024 | País (agregado) + **microdatos 2024 (n = 3 000)** en `microdatos/` | CSV + glosario XLSX + codebook JSON | `inspeccionar_findex.py`, `analizar_findex_microdatos.py` | ✅ **Se queda.** Penetración, % que paga el saldo completo y, con los microdatos, perfil de tarjetahabientes por sexo, edad e ingreso (solo 177 con tarjeta) |
| `rbi_mobile_banking/` | **RBI** — Mobile Banking Statistics (espejo IDP) | 2011 → 2025-12, mensual | Banco × mes | CSV | `inspeccionar_mobile_banking.py` | ⚠️ **Proxy débil** de `Mobile_App_Login` |
| `mospi_plfs_2023_24/` | **MoSPI** — PLFS: nota de prensa del informe anual 2023-24 y boletín trimestral abr-jun 2024 (+ ficha DDI `PLFS_2023_24_metadata_DDI.json`) | 2023-24 | País | PDF (+ .txt) + JSON de metadata | `inspeccionar_pdfs.py` | ⚠️ **Contexto.** Microdatos **no obtenidos** (el portal exige registro y no se pudo completar). Distribución por tipo de empleo; los ingresos de la población general **no** son los de tarjetahabientes |
| `worldbank_wdi_india/` | **Banco Mundial** — World Development Indicators | 2000 → 2025 | País | CSV | `descargar_wdi.py` | ⚠️ **Contexto.** Ingreso per cápita, quintiles, pirámide de edad, tasa de cambio e IPC (para deflactar) |
| `india_cibil_banco/` | **Kaggle** (saurabhbadole) — Leading Indian Bank & CIBIL Real-World Dataset | sin fecha | **Cliente** (51 336) | 2 XLSX | `pipeline_03b_silver_clientes.py` | ✅ **Se queda.** Clientes reales de India con buró CIBIL, ingreso y clase de riesgo del banco. Banco no identificado; sin mora observada |
| `india_ltfs_vehiculos/` | **L&T Financial Services** — Vehicle Loan Default Prediction (Analytics Vidhya, 2019) | ago → oct 2018 | **Préstamo** (233 154) | CSV + diccionario XLSX | `pipeline_03b_silver_clientes.py` | ✅ **Se queda.** India, con **mora observada** en la 1.ª cuota. Préstamos de vehículo, no tarjeta |
| `india_amexpert_decipher/` | **American Express + Analytics Vidhya** — AmExpert decipHER 2021 | abr → jun (año no dado) | **Cliente** (32 820) | CSV + diccionario XLSX | `pipeline_03b_silver_clientes.py` | ✅ **Se queda.** Única base real de India con gasto, compras y cupo de tarjeta de crédito. Real por Benford, cupos redondos, errores de captura. Sin mora |
| `india_banco_transacciones/` | **Kaggle** (shivamb) — Bank Customer Segmentation | ago → oct 2016 | **Transacción** (1 048 567) | CSV | `pipeline_03b_silver_clientes.py` | ✅ **Se queda** (niveles): edad, sexo, saldo y monto. Real por fecha de relleno 1/1/1800, montos redondos y ritmo diario |
| `_descartados/india_cc_lead_jobathon/` | Analytics Vidhya — Credit Card Lead Prediction (Job-a-thon 2021) | — | Cliente (245 725) | CSV | — | ❌ **Descartado:** saldos idénticos repetidos entre clientes sin relación y primer dígito imposible. Ver su `LEEME.md` |
| `_descartados/india_loan_approval_cibil/` | Kaggle — Loan Approval Prediction (con CIBIL) | — | Solicitud (4 269) | CSV | — | ❌ **Descartado:** inventada (puntaje e ingreso uniformes, aprobación por umbral). Ver su `LEEME.md` |
| `_descartados/uci_default_taiwan/` | UCI — Default of Credit Card Clients (Yeh & Lien, 2009) | 2005 | Cliente (30 000) | XLS | — | ❌ **Descartado:** no es India (Taiwán). Su informe quedó en `Entrega/_descartado_taiwan/` |
| `_descartados/kaggle_cc_general/` | Kaggle — CC GENERAL | sin fecha | Cliente (8 950) | CSV | — | ❌ **Descartado:** país no identificado (no es India) |
| `_descartados/india_amexpert_2021/` | AmExpert CodeLab 2021 (American Express) | — | Cliente (45 528) | CSV | — | ❌ **Descartado:** datos inventados para un concurso (apellidos de periodistas de Reuters como nombres, el código de relleno 365 243 días de empleo de la base Home Credit, uso del cupo casi uniforme, montos en USD). Ver su `LEEME.md` |
| `_descartados/kaggle_credit_card_spending_india/` | Kaggle *Credit Card Spending Habits in India* | 2013-2015 | Transacción | CSV | `inspeccionar_kaggle_spending.py` | ❌ **Descartado.** Es casi con certeza simulado: montos uniformes, ~25 % por tipo de tarjeta, medianas idénticas |

Scripts de descarga o filtrado: `descargar_worldbank.py` (Findex), `descargar_wdi.py` (WDI) y
`filtrar_rbi_credito_tarjetas.py` (reduce el CSV BSR de 227 MB a las 39 444 filas de tarjetas; el original se borró).

### Problemas de calidad detectados (y corregidos en los scripts)
- **RBI card stats 2022+**: mayo-2025 viene duplicado y la fecha `2026-01-03` es una copia mal fechada de marzo-2026.
  Además, en las columnas de retiro en ATM, los nombres `_val` y `_vol` están **invertidos** en el espejo.
- **RBI card stats**: los montos van en **₹ miles** (2022+) y en **₹ millones** (2011-2022). Se comprobó con el
  ticket POS: da ₹2 936, y Worldline reporta ₹3 031 para 1H 2025.
- **RBI BSR**: los montos van en **₹ crore**. Maharashtra concentra el 42 % de las cuentas porque muchos bancos las
  registran en su sede de Mumbai, no en el domicilio del cliente.
- **RBI mobile banking**: 167 filas duplicadas y la columna de monto cambia de unidad entre meses (saltos de x100).
  Se usa solo número de transacciones y clientes activos.
- **Findex**: India no publica las cifras de tarjeta de crédito por sexo, edad ni ingreso en la base agregada.

---

## 2. Cobertura por variable del sintético

Los valores reales son los que dan los scripts y los PDF. **Verifiquen las cifras de PDF en la página indicada**,
porque el texto se extrajo automáticamente de gráficos.

| Variable sintética | Sintético | Valor real | Fuente | ¿Comparable? |
|---|---|---|---|---|
| `Age` | ≤30: 38.4 % · 31-45: 40.4 % · >45: 21.2 % | Tarjetas vigentes SBI Card (mar-26): <30: 19 % · 31-45: 55 % · >45: 26 %. Nuevas cuentas: 30 / 50 / 20 %. **Findex 2024 (tarjetahabientes, ponderado, n=177): ≤30: 45.7 % · 31-45: 39.4 % · >45: 14.8 %** | SBI Card abr-2026, p.15; Findex microdatos | Sí (un emisor + encuesta nacional; n pequeño) |
| `Gender` | M 55.2 % · F 44.8 % | **Findex 2024 (microdatos, ponderado, n=177): M 63.8 % · F 36.2 %**. Penetración: hombres 5.9 %, mujeres 3.4 %. CRIF: las mujeres crecen más rápido "desde una base pequeña" | Findex microdatos; CRIF mar-2026, p.6 | Sí (n pequeño; margen de error amplio) |
| `Occupation` | Empleado privado + público: 57.1 % · Independiente + empresario: 27.0 % · Jubilado + estudiante: 15.9 % | Nuevas cuentas SBI Card: asalariados 61 % · independientes 39 %. Asalariados por empleador: Gobierno/PSU 34 %, Cat A 24 %, Cat B 42 % | SBI Card Q4 FY25, p.15 | Sí (agrupando categorías) |
| `Annual_Income` | Media ₹14.8 lakh, mediana ₹11.3 lakh | Población general (no tarjetahabientes): ingreso mensual de asalariados ~₹20 700 y de independientes ~₹13 300 (PLFS 2023-24, citado en el Economic Survey 2024-25; **verificar**). Ingreso per cápita y quintiles en WDI | PLFS / WDI | Solo contexto. Findex (microdatos) da quintiles: el 37.6 % de los tarjetahabientes está en el quintil más rico y solo el 10.3 % en el más pobre; penetración 2.4 % (Q1) → 8.7 % (Q5). Sirve para mostrar que el sintético representa la parte más rica |
| `Card_Type` | Gold 33.8 % … Signature 5 % | No hay estadística pública por variante de tarjeta. Sí hay concentración por emisor: HDFC 22 %, SBI 19 %, ICICI 16 %, Axis 14 % | RBI card stats | No directo |
| `Credit_Limit` | Media ₹7.1 lakh, mediana ₹3.96 lakh | Cupo promedio por cuenta en 2023: **₹1.34 lakh** (P10-P90 entre distritos: ₹73 k – ₹184 k) | RBI BSR | Sí (promedio) |
| `Card_Age_Months` | Media 53.6 | No encontrado | — | No |
| `Monthly_Spending` | Media ₹73 872 | **₹17 271** por tarjeta al mes (promedio de los últimos 12 meses, todas las tarjetas). SBI Card: gasto minorista ~₹1.64 lakh por tarjeta al año (~₹13.7 k al mes) | RBI card stats; SBI p.8 | Sí |
| `Monthly_Transactions` | Media 83 | **4.4** transacciones por tarjeta al mes | RBI card stats | Sí |
| `Avg_Transaction_Value` | Media ₹836 (agregado: ₹890) | **₹3 928** en total · POS ₹2 936 · online ₹4 959. Worldline 1H25: POS ₹3 031, online ₹5 330 | RBI; Worldline p.20 | Sí |
| `Online_Shopping_Spending` y demás categorías | Online 15 %, supermercado 24 %, servicios 16 %, combustible 14 %, restaurantes 12 %, entretenimiento 10 %, viajes 8 % | Canal online = **62.5 %** del gasto (RBI y SBI FY26). En POS (todas las tarjetas, Worldline): supermercado, restaurantes, ropa, hospitales, hoteles, farmacias, joyería y tiendas por departamento suman el 62 % del volumen | RBI; SBI p.9; Worldline p.28-29 | Parcial: el "online" del sintético es una categoría y el del RBI es un canal |
| `International_Transactions` | 40.7 % con al menos una | No encontrado en fuentes abiertas | — | No |
| `Outstanding_Balance` | Media ₹3.03 lakh | Saldo por cuenta: **₹28 k** (RBI BSR 2023). SBI Card: ₹25.8 k por tarjeta (mar-26). CRIF: ₹3.42 lakh crore / 109 M tarjetas ≈ ₹31 k (dic-25) | RBI BSR; SBI p.8; CRIF feb-26 p.5 | Sí |
| `Statement_Balance`, `Payment_Amount` | Medias ₹3.66 lakh / ₹2.79 lakh | No publicado directamente | — | No |
| `Payment_Ratio` | 3.4 % con PR = 1; 35.5 % con PR ≥ 0.95 | Findex 2024: **87 %** de quienes usaron tarjeta pagaron todo a tiempo (microdatos: 86 de 95 = 90.5 % sin ponderar). SBI Card: saldo = transactor 46 % · revolver 22 % · EMI 32 % | Findex; SBI p.8 | Sí (con matices de definición) |
| `Credit_Utilization` | Media 0.43 (agregado 0.43) | **0.21** agregado nacional (2023). Mediana entre distritos: 0.25 | RBI BSR | Sí |
| `Cash_Advance_Amount` | 29.7 % lo usa | ~**0.6 %** de las tarjetas hace un retiro en ATM al mes; retiro promedio ₹5 580 | RBI card stats | Sí (aprox.) |
| `EMI_Count` | 83.7 % con al menos 1 EMI | 32 % del saldo de SBI Card está en EMI; CRIF habla de un giro hacia productos EMI | SBI p.8; CRIF p.50 | Parcial |
| `Reward_Points_*` | — | No hay estadística pública | — | No |
| `Mobile_App_Login` | Media 33 al mes | ~**67** transacciones de banca móvil por cliente activo al mes (2025, incluye UPI; no son logins) | RBI mobile banking | Proxy débil |
| `Credit_Score` | Media 629, mediana 638, máx. 792 | **CIBIL CMI mar-25 (CreditVision 300-900, consumidores con crédito activo):** super prime (791-900) 7 % · prime plus (771-790) 18 % · prime (731-770) 31 % · near prime (681-730) 22 % · subprime (≤680) 23 % (suma 101 % por redondeo). El sintético cae casi todo en subprime/near prime (~45 % real). Morosidad: PAR 31-90 de tarjetas 2.1 % (CRIF dic-25), GNPA SBI Card 2.41 % | TransUnion CIBIL CMI jun-2025, p.15 (verificar en la página); CRIF p.51-53; SBI p.4 | Sí (por tramos; escala CreditVision ≠ score de la base y población distinta) |
| Contexto de penetración | 50 000 clientes | Solo el **4.6 %** de los adultos indios tiene tarjeta de crédito (2024). Hay 114-118 M de tarjetas | Findex; RBI | Clave para interpretar |

### Lectura rápida (sin hacer el análisis por ustedes)
El sintético parece un cliente **mucho más intensivo** que el tarjetahabiente real promedio de India:
- unas 4 veces más gasto mensual;
- unas 19 veces más transacciones al mes, con un ticket unas 4 veces más bajo;
- cerca de 10 veces más saldo;
- el doble de utilización;
- unas 50 veces más uso de avances en efectivo.
La edad también está más cargada hacia menores de 30 que la cartera de SBI Card.

---

## 3. Qué no se consiguió
- **Clientes de tarjeta de crédito de India con mora observada**: no hay ninguna base pública. El riesgo sale del
  banco con CIBIL (clase del banco) y de L&T (mora en préstamos de vehículo); el gasto, de AmExpert decipHER, que no
  trae mora. Ninguna base une gasto y riesgo del mismo cliente.
- Se consideraron y no se usaron: Home Credit Default Risk y AmEx Default Prediction 2022 (no dicen el país),
  microdatos AIDIS del NSS (deuda de los hogares, sin tarjeta ni gasto), IHDS (exige registro en ICPSR) y
  CMIE Consumer Pyramids (de pago), Dream Housing Finance (614 filas, origen desconocido).
- **Microdatos de ingreso por persona (PLFS) e IHDS**: exigen cuenta propia en microdata.gov.in o ICPSR. Si el equipo
  se registra, se pueden añadir para comparar el ingreso y la ocupación del sintético con la población india.
- **Ingresos del PLFS (microdatos)**: https://microdata.gov.in/NADA/index.php/catalog/213 exige registro y no se pudo
  descargar; solo se guardó la ficha DDI. Es opcional: el ingreso de la población general no es el de los
  tarjetahabientes. Como contexto se usan WDI y la nota de prensa del PLFS.
- **Tablas del RBI directamente** (rbi.org.in / rbidocs): tienen protección anti-bots. Se usó el espejo de India Data
  Portal (https://indiadataportal.com), que cita al RBI como fuente. No hace falta bajarlas a mano.
- Resueltos a mano: distribución del CIBIL score (`transunion_cibil_cmi/`) y microdatos de Findex
  (`worldbank_findex_india/microdatos/`).

## 4. URLs de origen
- Banco indio + CIBIL: https://www.kaggle.com/datasets/saurabhbadole/leading-indian-bank-and-cibil-real-world-dataset (copia del espejo https://github.com/msms-dev/Bank_CIBIL_Credit_Scores_Prediction; ver `bronze/india_cibil_banco/LEEME.md`)
- L&T Vehicle Loan Default: https://www.kaggle.com/datasets/mamtadhaker/lt-vehicle-loan-default-prediction (copia del espejo https://github.com/NishantBhavsar/ltfs-vehicle-loan-default-prediction; ver `bronze/india_ltfs_vehiculos/LEEME.md`)
- AmExpert decipHER: https://github.com/JayAnnKay/AmExpert-decipHer---Hackathon (ver `bronze/india_amexpert_decipher/LEEME.md`)
- Transacciones de un banco indio: https://www.kaggle.com/datasets/shivamb/bank-customer-segmentation (copia de https://github.com/ashraf699/Bank_Customer_Segmentation_Analysis)
- Descartada Credit Card Lead: https://github.com/Akhil-Krishnan/Analytics-Vidhya-Hackathon-Credit-Card-Lead-Prediction
- Descartadas: UCI Taiwán https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients · CC GENERAL https://www.kaggle.com/datasets/arjunbhasin2013/ccdata · AmExpert https://github.com/kulkarni-vishwanath/AmExpertCodeLab-2021
- RBI card stats 2022+: https://ckandev.indiadataportal.com/dataset/eb565ca6-aa06-47fd-9c81-05c7ed6c538b/resource/1bb59cb1-6965-4c02-88ab-82333f101f5b/download/bankwise_atm_pos_card_statistics_2022_onwards.csv (origen: https://rbi.org.in/Scripts/ATMView.aspx)
- RBI card stats 2011-2022: https://ckandev.indiadataportal.com/dataset/eb565ca6-aa06-47fd-9c81-05c7ed6c538b/resource/7f303693-2dd0-42e7-9a70-d7a9cd917f66/download/bankwise-atm-pos-card-statistics-20112022.csv
- RBI BSR (crédito SCB): https://ckandev.indiadataportal.com/dataset/eb565ca6-aa06-47fd-9c81-05c7ed6c538b/resource/733d27c5-e6a7-4cbf-a03e-b7cda032b608/download/credit-by-scheduled-commercial-banks.csv
- RBI mobile banking: https://ckandev.indiadataportal.com/dataset/eb565ca6-aa06-47fd-9c81-05c7ed6c538b/resource/7db4c888-ac0c-4820-9982-c4ea04307f4b/download/mobile-banking-statistics.csv
- Global Findex 2025: https://www.worldbank.org/en/publication/globalfindex/download-data · microdatos: https://microdata.worldbank.org (IND_2024_FINDEX_v02_M)
- TransUnion CIBIL CMI: https://www.transunioncibil.com/lp/cmi-report-june-2025
- WDI: https://api.worldbank.org/v2/country/IND/indicator/...
- SBI Card: https://www.sbicard.com/en/who-we-are/business-presentations.page
- CRIF High Mark: https://www.crifhighmark.com/media/6260/how-india-lends-feb-2026.pdf (y los demás en la carpeta)
- Worldline: https://worldline.com/content/dam/worldline/local/en-in/documents/main-page11111/Worldline-India-Digital-Payment-Report-1H-2025-1.pdf
- MoSPI PLFS: https://mospi.gov.in/sites/default/files/press_release/Press_note_AR_PLFS_2023_24_22092024.pdf y https://mospi.gov.in/sites/default/files/publication_reports/Quarterly_Bulletin_PLFS_April_June_2024.pdf
