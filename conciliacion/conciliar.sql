-- Agrupar primero evita multiplicar importes al cruzar referencias repetidas.
WITH b AS (
  SELECT referencia, COUNT(*) AS depositos, SUM(centavos) AS banco_ct
  FROM banco GROUP BY referencia
), r AS (
  SELECT referencia, COUNT(*) AS registros, SUM(centavos) AS interno_ct
  FROM interno GROUP BY referencia
), claves AS (
  SELECT referencia FROM b UNION SELECT referencia FROM r
)
SELECT referencia, COALESCE(depositos,0) AS depositos,
       COALESCE(registros,0) AS registros, banco_ct, interno_ct,
       COALESCE(banco_ct,0) - COALESCE(interno_ct,0) AS diferencia_ct,
       CASE WHEN depositos > 1 OR registros > 1 THEN 'Repetida'
            WHEN depositos IS NULL THEN 'Solo interno'
            WHEN registros IS NULL THEN 'Solo banco'
            WHEN banco_ct <> interno_ct THEN 'Importe distinto'
            ELSE 'Conciliada' END AS estado
FROM claves LEFT JOIN b USING(referencia) LEFT JOIN r USING(referencia)
ORDER BY referencia;
