# AmExpert decipHER 2021 — clientes de tarjeta de un banco indio

- **Origen:** *AmExpert decipHER – Women's Machine Learning Hackathon* (American Express y Analytics Vidhya, India, 2021).
  Tarea del concurso: predecir el gasto promedio con tarjeta de crédito de los 3 meses siguientes.
  Copia bajada del espejo https://github.com/JayAnnKay/AmExpert-decipHer---Hackathon (`train.csv`,
  `Data_Dictionary.xlsx`, `README_repo.md`). Descargado el 2-dic-2026. sha256 (16) de train.csv: `dfa7ce0fde8963bf`.
- **Contenido:** 32 820 clientes × 44 columnas: edad, sexo, tipo de cuenta, región (código), cupo de la tarjeta, gasto
  y número de transacciones con tarjeta de crédito y débito en abril, mayo y junio, abonos y cargos de la cuenta,
  préstamos con otros bancos, cuota EMI, inversiones (DEMAT, depósito a plazo, seguros) y el gasto con tarjeta de los
  3 meses siguientes (`cc_cons`). Montos en rupias.
- **No confundir** con `_descartados/india_amexpert_2021/` (AmExpert *CodeLab* 2021), que es inventada.

## Por qué la consideramos real (pruebas en el informe y en el pipeline)
- Los montos de gasto, abonos y cargos cumplen la ley de Benford (desviación media del primer dígito 0,002–0,018).
- El cupo es un número redondo, como lo fija un banco: 99,9 % múltiplos de ₹1 000, los más comunes ₹1 00 000,
  ₹75 000, ₹30 000 y ₹50 000. El abono máximo del mes también se amontona en cifras redondas (salarios y transferencias).
- Tiene los errores de una base de verdad: 25 edades imposibles (hasta 224), 15 cupos vacíos, 0 o ₹1, gastos sin número
  de transacciones, 42 inversiones negativas.
- Los niveles cuadran con India: 86 % hombres; cupo mediano ₹75 000 (RBI BSR 2023: ₹1,34 lakh promedio por cuenta);
  uso mensual del cupo mediano 0,11.
- Términos propios de India: DEMAT, EMI, cuenta corriente / de ahorros.

## Límites
- No se nombra el banco ni el año (el concurso fue en 2021). Los montos pueden venir enmascarados por el organizador.
- **No trae mora ni puntaje**: sirve para la estructura del gasto (capacidad y frecuencia), no para el riesgo.
- Licencia: datos publicados para el concurso; uso académico.
