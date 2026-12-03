# Transacciones de un banco indio (ago–oct 2016)

- **Origen:** Kaggle *Bank Customer Segmentation (1M+ Transactions)* (https://www.kaggle.com/datasets/shivamb/bank-customer-segmentation),
  descrita como transacciones de un banco de India. Copia bajada del espejo
  https://github.com/ashraf699/Bank_Customer_Segmentation_Analysis (`input/bank_transactions_original.csv`).
  Descargado el 2-dic-2026. sha256 (16): `c3c5f92da4c2b15e`.
- **Contenido:** 1 048 567 transacciones × 9 columnas: ID de transacción y de cliente, fecha de nacimiento, sexo,
  ciudad, saldo de la cuenta, fecha y hora, monto (INR). Fechas del 1-ago al 21-oct-2016.

## Por qué la consideramos real
- La fecha de nacimiento de relleno `1/1/1800` aparece 57 339 veces (típico de un sistema bancario), y el 1 de enero
  está sobrerrepresentado.
- Los montos se amontonan en cifras redondas (₹100, ₹200, ₹50, ₹500, ₹1 000) y los saldos cumplen Benford (0,002).
- La hora de las transacciones tiene un ritmo diario con mínimo de madrugada y pico a las 20–21 h.
- Ciudades de India (Mumbai, Nueva Delhi, Bangalore, Gurgaon…); 73 % de titulares hombres.

## Límites
- **El `CustomerID` no identifica a una persona**: 141 466 IDs tienen distinta fecha de nacimiento entre sus
  transacciones. Se usa la transacción como unidad.
- Son transacciones de cuenta (no se sabe si con tarjeta de crédito); no hay ingreso, cupo ni mora.
- El año de nacimiento viene con 2 dígitos: los leídos después de 2016 se pasan al siglo XX.
