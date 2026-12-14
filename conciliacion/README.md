# Conciliación de pagos con Python y SQLite

**¿Basta con comparar los totales?** En las referencias P091 a P094 hay dos diferencias de +25 MXN y dos de −25 MXN. El saldo neto es cero, pero hay que aclarar 100 MXN en diferencias absolutas. Por eso el análisis compara cada referencia por separado.

[Resultado completo](resultado.csv) · [Consulta SQL](conciliar.sql) · [Proceso en Python](conciliar.py)

![Resumen de la conciliación](vista.png)

## Resultado del ejemplo

| Estado | Referencias | Siguiente paso |
|---|---:|---|
| Conciliada | 90 | Aceptar la coincidencia |
| Importe distinto | 4 | Comparar con el comprobante |
| Solo interno | 2 | Verificar la fecha de acreditación |
| Solo banco | 2 | Identificar el cobro |
| Repetida | 2 | Revisar si hubo pagos parciales |

Los dos archivos de entrada son ficticios. Se espera un depósito y un registro interno por referencia. En P099 y P100 los totales coinciden, pero una fuente contiene dos movimientos. La consulta prioriza esta alerta incluso cuando la diferencia es cero. Una referencia repetida no demuestra un cobro doble.

## Reproducir el análisis

Desde esta carpeta, con Python 3.9 o posterior y sin instalar paquetes, ejecuta lo siguiente en Windows.

```powershell
py conciliar.py
py prueba.py
```

En Linux o macOS sustituye `py` por `python3`. La prueba comprueba los resultados del ejemplo original. Cada ejecución regenera `resultado.csv`.

Python normaliza las referencias de [banco.csv](banco.csv) e [interno.csv](interno.csv) y valida importes positivos en centavos. SQL suma cada fuente antes del cruce y conserva las referencias que aparecen en una sola. Las celdas vacías representan importes ausentes. La diferencia es banco menos registro interno, considerando cero el lado ausente. Este ejemplo cubre un solo corte y excluye devoluciones.

## Análisis y captura

La diferencia absoluta de las diez alertas suma $1,557.64 MXN, incluidos los registros sin contraparte. Es un monto por investigar, no una pérdida comprobada.

- [Proyecto Pagos en Power BI](powerbi/) y [controles de verificación](../POWERBI.md).
- [Macros VBA de captura](vba/) para revisar cómo se transponen registros de un formulario de Excel. Son un caso independiente del cruce de movimientos.
