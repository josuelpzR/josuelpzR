# E-commerce · Rentabilidad y devoluciones

![Resultados de la tienda de accesorios](vista.png)

**Decisión.** Los cascos representan $10,117,375 MXN en ventas netas. La tasa de devolución de cascos en Marketplace (8.99 %) supera a Web (7.78 %) y App (7.85 %). Revisaría los motivos de devolución en Marketplace y probaría una guía de tallas antes de invertir en promoción.

## De las órdenes al reporte

1. [Python](analizar.py) simula 40,392 pedidos entre enero de 2024 y diciembre de 2025 en SQLite en memoria. Usa una semilla fija. Volumen, estacionalidad y riesgo de devolución son supuestos del generador.
2. [SQL](tienda.sql) ordena las compras de cada cliente con ROW_NUMBER, compara meses con LAG y clasifica las categorías por canal con DENSE_RANK.
3. [Power BI](powerbi/) carga el [detalle mensual](detalle.csv) para filtrar por mes, canal y categoría. [Guía](../POWERBI.md).

Ejecutar `python ventas/analizar.py` desde la raíz. Revisar [ranking](ranking.csv), [comparación mensual](mensual.csv) y [serie diaria](diario.csv). El [pronóstico](../pronostico/) usa la serie diaria y el [reporte automatizado](../reportes/) consume el cierre mensual.

Una fila de entrada equivale a un pedido de una sola categoría. Se admiten devoluciones completas con recuperación del costo del producto. El ingreso neto descuenta devoluciones. El ticket divide ese ingreso por pedidos conservados. El margen bruto excluye envíos, publicidad y comisiones. La recurrencia cuenta pedidos posteriores al primero, incluso si se devolvieron. Los reembolsos se imputan al día del pedido.
