import pandas as pd
import sys
import os
from sqlalchemy import create_engine

sys.path.append(os.path.join(os.path.dirname(__file__), "../extract"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../transform"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from extract_csv import extract_csv
from clean_data import clean_data
from enrich_data import enrich_data
from config import DATABASE_URL

def get_or_create_id(engine, tabla: str, columna: str, valor: str) -> int:
    """Busca el id de un valor en una tabla; si no existe, lo inserta."""
    with engine.connect() as conn:
        result = conn.execute(
            f"SELECT id FROM {tabla} WHERE {columna} = %s", (valor,)
        ).fetchone()
        if result:
            return result[0]
        else:
            conn.execute(
                f"INSERT INTO {tabla} ({columna}) VALUES (%s)", (valor,)
            )
            conn.commit()
            result = conn.execute(
                f"SELECT id FROM {tabla} WHERE {columna} = %s", (valor,)
            ).fetchone()
            return result[0]

def load_to_postgres(df: pd.DataFrame):
    engine = create_engine(DATABASE_URL)

    # Mapear proveedor -> proveedor_id usando la tabla ya existente
    proveedores = pd.read_sql("SELECT id, nombre FROM proveedores", engine)
    mapa_proveedores = dict(zip(proveedores["nombre"], proveedores["id"]))

    # Mapear ruta (origen-destino) -> ruta_id
    rutas = pd.read_sql("SELECT id, origen, destino FROM rutas", engine)
    rutas["codigo"] = rutas["origen"].str[:3].str.upper() + "-" + rutas["destino"].str[:3].str.upper()
    mapa_rutas = dict(zip(rutas["codigo"], rutas["id"]))

    df = df.copy()
    df["proveedor_id"] = df["proveedor"].map(mapa_proveedores)
    df["ruta_id"] = df["ruta"].map(mapa_rutas)

    df_final = df[["fecha", "proveedor_id", "ruta_id", "costo", "peso_kg", "costo_por_kg"]]

    df_final.to_sql("fletes", engine, if_exists="append", index=False)
    print(f"✅ {len(df_final)} fletes cargados a Postgres")

if __name__ == "__main__":
    df = extract_csv()
    df = clean_data(df)
    df = enrich_data(df)
    load_to_postgres(df)