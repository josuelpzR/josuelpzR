# Josué López Ramírez

**Análisis de datos · Inteligencia de negocios · Automatización**  
Guadalajara, México · Egresado de Física de la Universidad de Guadalajara

Trabajo con Python, SQL, Power BI y Power Query. Me interesa entender por qué dos cifras difieren, cómo detectar errores antes del cierre y cómo comprobar si un modelo mejora una decisión. También doy clases de matemáticas y física.

## Proyectos

| Caso | Pregunta | Herramientas |
|---|---|---|
| [Conciliación bancaria](conciliacion/) | ¿Qué pagos siguen pendientes aunque los importes coincidan? | SQLite, Python, Power BI, [VBA](conciliacion/vba/) |
| [Ventas de e-commerce](ventas/) | ¿Qué categoría lidera las ventas y dónde se devuelve más? | SQL, Power Query, DAX |
| [Rendimiento ciclista](ciclismo/) | ¿Cómo cambian volumen y velocidad según el desnivel? | Python, API de Strava, Power BI |
| [Predicción de ventas](pronostico/) | ¿Se puede mejorar el pronóstico de la semana anterior? | Python, scikit-learn, series temporales |
| [Cierre mensual automatizado](reportes/) | ¿Cómo explicar el cambio mensual sin delegar los cálculos a la IA? | n8n, Python, API local, Ollama |
| [Tesis de Física](tesis-fnirs/) | ¿Cómo separar las señales superficiales de la respuesta hemodinámica? | MATLAB, fNIRS, procesamiento de señales, GLM |

## Una decisión a partir de los datos

[![Ventas mensuales y por categoría de la tienda de prueba](ventas/vista.png)](ventas/)

Los cascos generan el mayor ingreso en los tres canales, pero en Marketplace se devuelve el 8.99 % de los pedidos de esa categoría. Antes de aumentar la inversión en ese canal, revisaría las guías de tallas y los motivos de devolución. Las cifras del ejemplo permiten localizar el problema. Para atribuirle una causa se necesitan más datos.

[Ver la consulta SQL](ventas/tienda.sql) · [Explorar el ranking](ventas/ranking.csv) · [Abrir el proyecto de Power BI](ventas/powerbi/)

## Reproducción

Los cinco casos de aplicación usan datos simulados. Las cifras describen pruebas del portafolio y no resultados comerciales de clientes. El código de tesis y los módulos de Excel se presentan por separado de sus datos originales.

Con Python 3.12, desde la raíz del repositorio y en un entorno virtual activo, ejecutar lo siguiente.

```bash
python -m pip install -r requirements.txt
python verificar.py
```

La verificación regenera datos, predicciones, gráficos y proyectos Power BI de ejemplo. Para conservar personalizaciones, trabajar sobre otra copia. Las pruebas no consultan cuentas personales ni requieren credenciales. [Guía de Power BI](POWERBI.md) · [Pruebas](verificar.py)
