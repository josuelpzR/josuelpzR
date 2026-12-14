-- Cada pedido pertenece a un canal y una categoría. Los reembolsos son totales.
CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL,
    comprador INTEGER NOT NULL,
    canal TEXT NOT NULL,
    categoria TEXT NOT NULL,
    unidades INTEGER CHECK(unidades > 0),
    facturado_ct INTEGER NOT NULL CHECK(facturado_ct > 0),
    costo_ct INTEGER NOT NULL CHECK(costo_ct >= 0),
    devuelto INTEGER NOT NULL CHECK(devuelto IN (0,1))
);
CREATE VIEW operaciones AS
SELECT *, substr(fecha,1,7) AS mes,
       facturado_ct * (1-devuelto) AS neto_ct,
       (facturado_ct-costo_ct) * (1-devuelto) AS margen_ct,
       ROW_NUMBER() OVER(PARTITION BY comprador ORDER BY fecha,id) AS compra
FROM pedidos;

CREATE VIEW detalle AS
SELECT mes, canal, categoria, COUNT(*) AS pedidos,
       SUM(devuelto) AS devoluciones, SUM(unidades * (1-devuelto)) AS unidades,
       SUM(facturado_ct) AS bruto_ct, SUM(neto_ct) AS neto_ct, SUM(margen_ct) AS margen_ct,
       SUM(compra>1) AS pedidos_recurrentes
FROM operaciones GROUP BY mes,canal,categoria;

-- La comparación se hace después de agregar para no mezclar segmentos.
CREATE VIEW mensual AS
WITH totales AS (
    SELECT mes, SUM(neto_ct) AS ventas, SUM(pedidos) AS pedidos,
           SUM(devoluciones) AS devueltos, SUM(margen_ct) AS margen
    FROM detalle GROUP BY mes
), comparacion AS (
    SELECT *, LAG(ventas) OVER(ORDER BY mes) AS anterior FROM totales
)
SELECT mes, pedidos, devueltos, ventas / 100.0 AS neto_mxn,
       ROUND(ventas / 100.0 / NULLIF(pedidos-devueltos,0),2) AS ticket_mxn,
       ROUND(100.0 * (ventas-anterior) / NULLIF(anterior,0),2) AS variacion_pct,
       ROUND(100.0 * margen / NULLIF(ventas,0),2) AS margen_pct
FROM comparacion ORDER BY mes;

CREATE VIEW diario AS
SELECT fecha, COUNT(*) AS pedidos, SUM(neto_ct)/100.0 AS neto_mxn
FROM operaciones GROUP BY fecha ORDER BY fecha;

CREATE VIEW ranking AS
WITH c AS (
    SELECT canal, categoria, SUM(neto_ct)/100.0 AS neto_mxn,
           ROUND(100.0*SUM(devoluciones)/SUM(pedidos),2) AS tasa_devolucion_pct
    FROM detalle GROUP BY canal,categoria
)
SELECT *, DENSE_RANK() OVER(PARTITION BY canal ORDER BY neto_mxn DESC) AS posicion
FROM c ORDER BY canal,posicion;
