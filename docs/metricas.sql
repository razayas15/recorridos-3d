-- Base D1 "recorridos-3d-metricas": un contador por día, sitio, unidad, tipo de evento y canal.
CREATE TABLE IF NOT EXISTS eventos (
  dia TEXT NOT NULL, sitio TEXT NOT NULL, unidad TEXT NOT NULL, tipo TEXT NOT NULL,
  canal TEXT NOT NULL DEFAULT 'directo', n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (dia, sitio, unidad, tipo, canal)
);
-- Resumen por unidad (pegar en la consola de D1):
-- SELECT sitio, unidad, SUM(CASE WHEN tipo='vista' THEN n END) AS vistas,
--        SUM(CASE WHEN tipo='whatsapp' THEN n END) AS whatsapp
-- FROM eventos GROUP BY sitio, unidad ORDER BY vistas DESC;
