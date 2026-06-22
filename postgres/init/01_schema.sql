CREATE TABLE proveedores (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE rutas (
    id SERIAL PRIMARY KEY,
    origen VARCHAR(50) NOT NULL,
    destino VARCHAR(50) NOT NULL,
    distancia_km NUMERIC(10,2)
);

CREATE TABLE fletes (
    id SERIAL PRIMARY KEY,
    fecha DATE NOT NULL,
    proveedor_id INTEGER REFERENCES proveedores(id),
    ruta_id INTEGER REFERENCES rutas(id),
    costo NUMERIC(12,2),
    peso_kg NUMERIC(10,2),
    costo_por_kg NUMERIC(10,4),
    creado_en TIMESTAMP DEFAULT NOW()
);

INSERT INTO proveedores (nombre) VALUES
    ('TransCargo'), ('LogiRápido'), ('FleteMax');

INSERT INTO rutas (origen, destino, distancia_km) VALUES
    ('Bogotá', 'Medellín', 415.0),
    ('Bogotá', 'Cali', 460.0);