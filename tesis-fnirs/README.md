# Tesis · Procesamiento de señales fNIRS en MATLAB

[Leer el programa principal](sep27.m) · Física, Universidad de Guadalajara

¿Cómo estimar la respuesta hemodinámica de cada canal cuando el movimiento y las señales superficiales afectan la medición? Este programa procesa archivos SNIRF de espectroscopia funcional de infrarrojo cercano. Publico la lógica de análisis sin mediciones individuales.

| Etapa | Decisión en el código |
|---|---|
| Señal inicial | Estimar la frecuencia de muestreo, aplicar TDDR y mediana móvil de 0.4 s. Usar los primeros 5 s como referencia. |
| Densidad óptica | Calcular −log(I/I₀), aplicar Butterworth entre 0.01 y 0.2 Hz y quitar la tendencia. |
| Componente superficial | Ajustar los canales largos con las mediciones de canales de hasta 10 mm y sustraer la contribución estimada. |
| Calibración | Ordenar las longitudes de onda, estimar concentraciones de HbO y HbR y corregir saltos detectados en HbT con wavelets. |
| Modelo lineal general | Construir un regresor del estímulo con la respuesta hemodinámica, su derivada y un intercepto. Estimar coeficientes, estadísticos t y valores p por canal. |

## Alcance y reproducción

La versión pública de `sep27.m` sustituye rutas personales por relativas, comprueba dependencias y elimina un bloque comentado duplicado. Conserva la lógica de cálculo. El bucle busca hasta 28 archivos de la sesión 001. Ese límite no acredita que todos se procesaran.

1. En MATLAB se requieren Signal Processing Toolbox y Statistics and Machine Learning Toolbox. Agregar a `funciones/` las dependencias del laboratorio indicadas abajo o tenerlas en el path.
2. Colocar únicamente archivos autorizados en `privado/01_Pre/` con el patrón `Subj001_Sess001.snirf`. Ejecutar `sep27` desde esta carpeta en una sesión nueva, pues el script limpia el espacio de trabajo.
3. Los resultados .mat se escriben en `privado/Resultados/`. Conservarlos fuera del repositorio. La repetición sustituye los resultados del mismo identificador.

Faltan los archivos de medición y las funciones externas `leernodo`, `TDDR_`, `parespordistanciayrho`, `GetExtinctions`, `cwfnirs_calibrate`, `detect_wavelet_artifacts_fast`, `remove_step_offsets` y `respuestahemodinamica`. El programa es una muestra de código científico. El análisis completo requiere esos insumos.

Antes de interpretar resultados se debe verificar la correspondencia temporal de los eventos, la disponibilidad de longitudes de onda y el rango de la matriz de diseño. Los valores p del script son nominales. La autocorrelación temporal y las comparaciones múltiples requieren evaluación adicional.
