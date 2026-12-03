# Descartada: Credit Card Lead Prediction (Analytics Vidhya Job-a-thon, mayo 2021)

- **Origen:** concurso de Analytics Vidhya («Happy Customer Bank» quiere vender tarjetas de crédito a sus clientes).
  Copia del espejo https://github.com/Akhil-Krishnan/Analytics-Vidhya-Hackathon-Credit-Card-Lead-Prediction.
  Descargado el 2-dic-2026. sha256 (16) de train.csv: `538b34f436d19305`. 245 725 clientes × 11 columnas.
- **Por qué se descarta (parece fabricada o muy alterada):**
  - El saldo promedio se repite exacto entre clientes sin nada en común: 33 347 pares, 15 683 tríos y grupos de hasta
    6 o más (de 135 292 valores distintos para 245 725 clientes). En saldos reales con 6–7 cifras eso casi no pasa.
  - El primer dígito del saldo no cumple Benford ni ninguna forma natural: el 1 sale 32,7 % y el 2 solo 9,1 %, menos
    que el 3, 4, 5 y 6.
  - La antigüedad (Vintage) tiene conteos casi idénticos entre meses: 13, 14, 15, 19, 20 y 21 meses tienen entre
    12 032 y 12 338 clientes cada uno.
  - 45 % mujeres y saldo mediano ₹8,9 lakh: lejos de cualquier cartera india publicada.
  - El banco es ficticio y no hay fecha.
