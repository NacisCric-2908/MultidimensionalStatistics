# Descartada: Loan Approval Prediction (con puntaje CIBIL)

- **Origen:** Kaggle *Loan-Approval-Prediction-Dataset* (archit9406), muy citada como «datos de préstamos de India con
  CIBIL». Copia del espejo https://github.com/developeranil65/Loan-approval-predictive-analytics. Descargado el
  2-dic-2026. sha256 (16): `4b5cd093d178378f`. 4 269 solicitudes × 13 columnas (ingreso anual, monto, plazo, puntaje CIBIL,
  activos, aprobación).
- **Por qué se descarta (es inventada):**
  - El puntaje CIBIL está repartido de forma uniforme entre 300 y 900: los 10 tramos tienen entre 409 y 457
    solicitudes. En India el 23 % está en 680 o menos (CIBIL CMI); una cartera real no es plana.
  - El ingreso anual también es uniforme (10 tramos con 383–453) y solo toma 98 valores, todos múltiplos de ₹1 00 000.
  - La aprobación es una regla: 10–11 % bajo 500 de puntaje y 99–100 % desde 600, sin importar lo demás.
  - Ingreso y monto se correlacionan 0,93, e ingreso y bienes de lujo, 0,93: el mismo patrón de «todo crece junto» que
    tiene el sintético.

## También se revisó y no se usó
- *Dream Housing Finance* (Analytics Vidhya, Loan Prediction): 614 solicitudes, sin fecha ni institución identificada;
  demasiado pequeña y de origen desconocido.
