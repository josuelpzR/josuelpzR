# Cierre mensual · Python, n8n e IA local opcional

En diciembre de 2025 las ventas simuladas bajaron 10.80 % frente a noviembre. Los pedidos cayeron 12.34 % y el ticket aumentó 2.65 %. El primer paso sugerido es comparar el volumen por canal. El cambio en devoluciones se expresa en puntos porcentuales.

[Flujo para importar](cierre.json) · [API de Python](resumen.py) · [Salida de ejemplo](ejemplo.json) · [Fuente](../ventas/mensual.csv)

## Ejecución local

1. Desde la raíz ejecutar `python reportes/resumen.py` para ver los indicadores o `python reportes/resumen.py --servir` para servirlos en http://127.0.0.1:8765/resumen.
2. En n8n local, importar el archivo cierre.json y usar el disparador manual. n8n debe compartir la red local de procesos del servicio Python. Dentro de un contenedor la dirección 127.0.0.1 apunta al propio contenedor. Para la prueba usar n8n nativo en el mismo equipo o alojar ambos procesos en el mismo espacio de red privado.
3. Revisar la salida de **Redactar informe**. El otro disparador está configurado para las 08:00 del día 1 de cada mes, hora de Ciudad de México. El flujo se entrega inactivo. Si se programa, la fuente debe estar actualizada con los últimos dos meses cerrados. El ejemplo siempre resume las últimas dos filas. No se envían mensajes.

## Qué hace la IA

Para probar un modelo ya instalado en Ollama ejecutar `python reportes/resumen.py --servir --modelo llama3.2`, sustituyendo el nombre según la instalación. El modelo local recibe solo indicadores agregados y propone una categoría de revisión. Python valida la opción y recupera una acción de un catálogo fijo. Si el modelo no responde o la opción es inválida, se aplican reglas y el resultado indica el origen.

Python calcula los importes y variaciones. El nodo de JavaScript redacta el texto a partir de esos valores. La salida incluida usa reglas. El servicio se limita a la interfaz local y a una ruta de lectura.
