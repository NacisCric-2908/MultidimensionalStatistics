# AmExpert CodeLab 2021 (HackerEarth / American Express) — DESCARTADA

Se bajó de https://github.com/kulkarni-vishwanath/AmExpertCodeLab-2021 (idéntica a la de justy3/credit_risk_model).
Parece de India (hackatón de AmEx India) y trae cupo, uso del cupo, credit score, ingreso y default, pero **no es real**:

- Los "nombres" de clientes son apellidos de periodistas de Reuters (Stempel 357 veces, Mutikani 257, Valetkevitch 244,
  Shalal-Esa 212…): fueron generados.
- `no_of_days_employed` = 365 252 en 8 098 clientes: es el código de relleno 365 243 de la base Home Credit (no India).
- El % de cupo usado es casi uniforme entre 0 y 99 (cada decil tiene ~4 200 clientes), y el cupo es un múltiplo casi
  fijo del ingreso (correlación 0,993). Montos en USD.
Por eso no se usa: tendría los mismos problemas del dataset sintético que se quiere contrastar.
