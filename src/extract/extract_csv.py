import pandas as pd
import os

RAW_PATH = os.path.join(os.path.dirname(__file__), "../../data/raw/fletes_enero.csv")

def extract_csv(path: str = RAW_PATH) -> pd.DataFrame:
    """Lee el CSV crudo de fletes y lo retorna como DataFrame."""
    df = pd.read_csv(path)
    print(f"✅ Extraídas {len(df)} filas desde {path}")
    return df

if __name__ == "__main__":
    df = extract_csv()
    print(df.head())