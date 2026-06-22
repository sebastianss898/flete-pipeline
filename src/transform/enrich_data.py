import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../extract"))
sys.path.append(os.path.dirname(__file__))
from extract_csv import extract_csv
from clean_data import clean_data

def enrich_data(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega métricas calculadas: costo_por_kg y marca de outlier."""
    df = df.copy()

    # 1. Costo por kilogramo (métrica clave para comparar fletes de distinto tamaño)
    df["costo_por_kg"] = df["costo"] / df["peso_kg"]

    # 2. Promedio y desviación de costo_por_kg por ruta
    promedio_ruta = df.groupby("ruta")["costo_por_kg"].transform("mean")
    std_ruta = df.groupby("ruta")["costo_por_kg"].transform("std")

    # 3. Marcar outlier: se desvía más de 1.5 desviaciones estándar del promedio de su ruta
    df["es_outlier"] = (df["costo_por_kg"] - promedio_ruta).abs() > (1.5 * std_ruta)

    print(f"✅ Datos enriquecidos: {df['es_outlier'].sum()} outliers detectados")
    return df

if __name__ == "__main__":
    df = extract_csv()
    df = clean_data(df)
    df = enrich_data(df)
    print(df[["fecha", "proveedor", "ruta", "costo", "peso_kg", "costo_por_kg", "es_outlier"]])