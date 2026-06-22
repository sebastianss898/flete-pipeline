import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../extract"))
from extract_csv import extract_csv

def parse_fecha_mixta(serie: pd.Series) -> pd.Series:
    """Parsea una columna de fechas con formatos mixtos (ISO y DD/MM/YYYY)."""
    # 1. Intenta primero el formato ISO (YYYY-MM-DD)
    fechas = pd.to_datetime(serie, format="%Y-%m-%d", errors="coerce")

    # 2. Para las que quedaron NaT, intenta DD/MM/YYYY
    faltantes = fechas.isna()
    fechas[faltantes] = pd.to_datetime(
        serie[faltantes], format="%d/%m/%Y", errors="coerce"
    )

    return fechas

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia fechas, nulos y duplicados."""
    df = df.copy()

    # 1. Unificar fechas (formatos mixtos)
    df["fecha"] = parse_fecha_mixta(df["fecha"])

    # 2. Rellenar nulos de costo con el promedio del mismo proveedor
    df["costo"] = df.groupby("proveedor")["costo"].transform(
        lambda x: x.fillna(x.mean())
    )

    # 3. Eliminar duplicados si los hay
    df = df.drop_duplicates()

    print(f"✅ Datos limpios: {len(df)} filas, {df['fecha'].isna().sum()} fechas nulas, {df['costo'].isna().sum()} costos nulos")
    return df

if __name__ == "__main__":
    df = extract_csv()
    df_limpio = clean_data(df)
    print(df_limpio)