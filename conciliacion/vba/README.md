# Excel VBA · Captura y normalización de registros

Estos módulos proceden del libro de trabajo original. El libro, sus formatos y los contratos quedan fuera del repositorio. Los archivos de texto permiten revisar cada operación sin habilitar macros. La comparación bancaria se implementa por separado en [SQL](../conciliar.sql).

| Módulo | Función |
|---|---|
| [1](Modulo1.bas) | Navegar entre Datos y Registro. |
| [2](Modulo2.bas) | Pasar a mayúsculas B4:V9 de la hoja activa. |
| [7](Modulo7.bas) | Insertar una fila en Datos, transponer los 30 valores de Registro!C6:C35 y limpiar campos auxiliares con otra rutina. |
| [8](Modulo8.bas) | Vaciar el formulario conservando C6 y C12. |

Adaptación para distribuir el código en texto plano. Se normalizaron nombres de módulos, se retiraron atributos de grabación, se declaró la variable rgColA y se añadió Option Explicit al último módulo.

## Prueba en un libro desechable

Usar solo una copia de prueba vacía con hojas Registro y Datos, sin fórmulas ni información personal. Importar los módulos desde el editor VBA. Escribir valores de ejemplo en Registro!C6:C35 y ejecutar guardar. Verificar que Datos!A4:AD4 coincida con la columna de entrada y que la fila previa baje una posición. La rutina no valida duplicados.

Las rutinas limpiar y limpiardatos borran celdas de la hoja activa. Ejecutarlas solo en Registro. Probar convmays en otra hoja vacía con texto de ejemplo, pues reemplaza fórmulas y valores por el texto mostrado. Los módulos no se ejecutan al abrir este repositorio.
