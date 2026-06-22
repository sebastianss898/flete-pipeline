import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))
from config import DATABASE_URL

st.set_page_config(page_title="Dashboard de Fletes", layout="wide")

@st.cache_resource
def get_engine():
    return create_engine(DATABASE_URL)

@st.cache_data(ttl=60)
def cargar_datos():
    engine = get_engine()
    query = """
        SELECT f.fecha, p.nombre AS proveedor, r.origen, r.destino,
               r.origen || '-' || r.destino AS ruta,
               f.costo, f.peso_kg, f.costo_por_kg
        FROM fletes f
        JOIN proveedores p ON f.proveedor_id = p.id
        JOIN rutas r ON f.ruta_id = r.id
        ORDER BY f.fecha
    """
    return pd.read_sql(query, engine)

st.title("🚚 Dashboard de Fletes")
st.caption("Pipeline: CSV → Limpieza → Postgres → Streamlit")

df = cargar_datos()

# --- KPIs ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de fletes", len(df))
col2.metric("Costo total", f"${df['costo'].sum():,.0f}")
col3.metric("Costo/kg promedio", f"${df['costo_por_kg'].mean():,.0f}")
col4.metric("Proveedores activos", df['proveedor'].nunique())

st.divider()

# --- Gráficas ---
col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("Costo promedio por ruta")
    costo_ruta = df.groupby("ruta")["costo_por_kg"].mean().sort_values(ascending=False)
    st.bar_chart(costo_ruta)

with col_der:
    st.subheader("Costo promedio por proveedor")
    costo_proveedor = df.groupby("proveedor")["costo_por_kg"].mean().sort_values(ascending=False)
    st.bar_chart(costo_proveedor)

st.divider()

st.subheader("Evolución del costo por kg en el tiempo")
evolucion = df.groupby("fecha")["costo_por_kg"].mean()
st.line_chart(evolucion)

st.divider()

st.subheader("Detalle de fletes")
st.dataframe(df, use_container_width=True)