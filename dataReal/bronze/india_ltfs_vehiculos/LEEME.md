# L&T Financial Services — Vehicle Loan Default (LTFS Data Science FinHack, 2019)

- **Qué es:** 233 154 préstamos de **vehículo de dos ruedas** (Hero, Honda, TVS…) desembolsados en India entre agosto y
  octubre de 2018 por L&T Financial Services, con la **mora observada**: `loan_default` = no pagó la primera cuota (EMI)
  en la fecha. Trae monto desembolsado, costo del vehículo, LTV, fecha de nacimiento, tipo de empleo, estado, documentos
  presentados, puntaje del buró (`PERFORM_CNS.SCORE` y su banda A–M) y el historial del buró (cuentas, activas, vencidas,
  saldos, cuotas, cuentas nuevas y morosas en 6 meses, antigüedad, consultas).
- **Archivos:** `train.csv` (la parte con mora conocida), `Data_Dictionary.xlsx`, `LTFS_FinHack.pdf` (enunciado).
- **Origen:** competencia LTFS Data Science FinHack (Analytics Vidhya, abril de 2019), también en Kaggle
  (https://www.kaggle.com/datasets/mamtadhaker/lt-vehicle-loan-default-prediction). Copia bajada del espejo
  https://github.com/NishantBhavsar/ltfs-vehicle-loan-default-prediction (carpeta `input/`). Descargado el 2-dic-2026.
- **Límite:** es crédito de vehículo, no de tarjeta. Sirve para lo que la base CIBIL no tiene: **mora observada después**
  de conocer al cliente.
