# Ciclismo · Carga semanal y velocidad

![Distancia semanal y ascenso por kilómetro](vista.png)

En la muestra sintética la semana del 20 de octubre tiene la mayor distancia (188.3 km). La del 24 de noviembre tiene la mayor velocidad (26.50 km/h). La carga y la velocidad responden a preguntas distintas. Comparar recorridos con desnivel similar ayuda a interpretar el rendimiento.

[Programa](rodadas.py) · [48 salidas simuladas](rodadas.csv) · [16 semanas](semanas.csv) · [Power BI](powerbi/) · [Guía](../POWERBI.md)

## Dos formas de uso

- `python ciclismo/rodadas.py` reproduce la demostración sin conexión.
- `python ciclismo/rodadas.py --strava` consulta la [API de Strava](https://developers.strava.com/docs/reference/#api-Activities-getLoggedInAthleteActivities) con un token OAuth de lectura propio y vigente en la variable de entorno STRAVA_ACCESS_TOKEN. El script no solicita credenciales de inicio de sesión ni renueva tokens. Solo lee las actividades visibles para el permiso otorgado. Hasta diez páginas de cien actividades. Mantener el token fuera de archivos y del historial de comandos.

Los datos de la cuenta se guardan en `privado/`, excluido de Git. Nunca se incorporan al informe público automático. Se conservan fecha local, lunes de la semana, distancia, segundos en movimiento, ascenso y velocidad. Se descartan identificadores, rutas y coordenadas en la exportación.

El código descarta identificadores repetidos, tiempos o distancias no positivos y deportes que no estén en su lista de modalidades ciclistas. Se suman distancias y segundos antes de dividir. Las semanas sin registros no se imputan y la última puede estar incompleta. El modo conectado requiere una cuenta propia y se prueba aparte.
