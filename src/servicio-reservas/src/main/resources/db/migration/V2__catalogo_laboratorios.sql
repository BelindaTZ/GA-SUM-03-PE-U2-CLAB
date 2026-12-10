-- Catalogo sintetico para el entorno experimental de CLAB.
-- No representa el inventario oficial.

INSERT INTO laboratorios (id_laboratorio, nombre)
VALUES
    (1, 'Laboratorio de prueba 1'),
    (2, 'Laboratorio de prueba 2'),
    (3, 'Laboratorio de prueba 3')
ON CONFLICT (id_laboratorio) DO NOTHING;