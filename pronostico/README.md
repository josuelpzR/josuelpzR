# Estimación de ventas a un día

![Comparación temporal en los últimos 120 días](vista.png)

**Resultado en la simulación.** El error absoluto medio pasó de $10,237.89 MXN a $7,744.28 MXN, una reducción de 24.4 %. El modelo subestima en promedio $2,421.89 MXN al día. Revisaría los picos de noviembre antes de utilizarlo para compras.

[Modelo](estimar.py) · [Métricas](metricas.csv) · [Predicciones por fecha](validacion.csv) · [Día siguiente](siguiente_dia.csv)

Ejecutar `python pronostico/estimar.py` desde la raíz sobre los 731 días de [ventas simuladas](../ventas/diario.csv). Se necesita conocer el cierre del día anterior. El calendario de campaña de noviembre es un supuesto conocido con anticipación.

| Elemento | Diseño |
|---|---|
| Referencia | Venta observada siete días antes. |
| Modelo | HistGradientBoostingRegressor con variables de calendario, rezagos semanales y medias móviles desplazadas. |
| Validación | Cuatro ventanas consecutivas de 30 días. El modelo se reentrena al inicio de cada ventana y recibe los cierres anteriores para cada predicción diaria. |
| Controles | Calendario completo, sin duplicados. Cambiar la venta de hoy no debe modificar los atributos de hoy. |
| Métricas | MAE en pesos, WAPE como suma de errores absolutos entre ventas totales, sesgo como promedio del pronóstico menos lo observado. |

La prueba evalúa 120 predicciones consecutivas a un día. Para pronosticar un mes entero desde una fecha fija habría que cambiar el diseño. No hay evidencia de que este desempeño se transfiera a otra tienda.
