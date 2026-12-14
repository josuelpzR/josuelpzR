# Tres informes editables de Power BI

Descargar el repositorio completo. Cada archivo PBIP se abre junto con sus directorios Report y SemanticModel en Power BI Desktop compatible con proyectos PBIP y el formato PBIR. Si la versión lo requiere, habilitar las opciones de proyectos y formato mejorado de informe y reiniciar Desktop. Abrir el archivo, pulsar **Actualizar** y verificar estos controles sin filtros.

| Proyecto | Control de datos | Interacción |
|---|---|---|
| [Pagos](conciliacion/powerbi/Pagos.pbip) | 100 referencias, 10 pendientes y 90 % de conciliación | Seleccionar Repetida y revisar P099 y P100. |
| [Tienda](ventas/powerbi/Tienda.pbip) | 40,392 pedidos, $27,460,222.75 MXN netos y 4.89 % devuelto | Seleccionar Cascos y comparar los canales. |
| [Rodadas](ciclismo/powerbi/Rodadas.pbip) | 2,501.2 km, 25.67 km/h y 26,244 m de ascenso | Seleccionar una semana y observar el tiempo en movimiento. |

Cada página incluye tres tarjetas, dos gráficos y una tabla. El modelo de importación incluye una tabla de Power Query con los valores de demostración y cinco medidas DAX en `model.bim`. El script [powerbi.py](powerbi.py) genera los tres proyectos desde los CSV locales de ejemplo, sin rutas personales ni acceso a Internet. El botón Actualizar vuelve a leer los valores incorporados. Para incorporar cambios en los CSV de demostración, ejecutar `python powerbi.py` en una copia sin editar.

Los importes base están en centavos y las medidas monetarias en pesos. Las tasas y la velocidad se recalculan sobre los totales del contexto filtrado. En pagos la diferencia absoluta se calcula antes de sumar para que dos errores opuestos no se compensen.

Las imágenes del portafolio se generan con [Matplotlib](graficas.py). Son resúmenes independientes de los archivos PBIP. La comprobación automática cubre referencias de archivos y medidas. La apertura y el comportamiento visual requieren Power BI Desktop.
