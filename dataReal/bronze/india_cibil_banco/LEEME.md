# Leading Indian Bank & CIBIL Real-World Dataset

- **Qué es:** 51 336 clientes (prospectos de crédito) de un banco grande de India, con dos tablas unidas por `PROSPECTID`:
  - `Internal_Bank_Dataset.xlsx` (26 columnas): líneas de crédito (*trade lines*) del cliente: totales, activas, cerradas,
    abiertas o cerradas en 6 y 12 meses, pagos perdidos, número por producto (tarjeta `CC_TL`, préstamo personal `PL_TL`,
    vivienda, auto, oro, consumo), antigüedad de la línea más vieja y de la más nueva (meses).
  - `External_Cibil_Dataset.xlsx` (62 columnas): datos del buró **TransUnion CIBIL**: morosidad (veces, nivel, días de atraso
    30+ y 60+, clasificación std/sub/dbt/lss del RBI), consultas de crédito (total, tarjeta, préstamo personal, 3/6/12 meses),
    uso de la tarjeta (`CC_utilization`) y del préstamo personal, edad, sexo, estado civil, educación, ingreso neto mensual (₹),
    meses en el empleo actual, `Credit_Score` y la clase de aprobación del banco `Approved_Flag` (P1 = mejor … P4 = peor).
- **Origen:** publicado en Kaggle como *Leading Indian Bank & CIBIL Real-World Dataset*
  (https://www.kaggle.com/datasets/saurabhbadole/leading-indian-bank-and-cibil-real-world-dataset).
  Kaggle exige iniciar sesión; la copia se bajó del espejo público
  https://github.com/msms-dev/Bank_CIBIL_Credit_Scores_Prediction. Descargado el 2-dic-2026.
- **Valor faltante:** la fuente usa `-99999` para "no aplica / sin dato" (p. ej. `CC_utilization` de quien no tiene tarjeta).
- **Por qué creemos que es real:** códigos de educación propios de India (SSC, 12TH), ingreso mensual en rupias con
  mediana de ₹23 000, 88 % hombres (el crédito formal en India es mayoritariamente masculino; ver el informe de CRIF *The Credit Goes to Her*), clasificación de cuentas del RBI
  (std/sub/dbt/lss), centinelas `-99999`, inconsistencias típicas de datos operativos (meses de empleo mayores que la
  edad, saldos sobre el sancionado) y relaciones contables exactas (`Tot_Active_TL + Tot_Closed_TL = Total_TL`).
  **Límite:** el publicador no nombra al banco ni la fecha de corte.
