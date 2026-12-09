import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

UMBRAL_KM = 5
ROJO = "#E0303080"
AZUL = "#1F5FD6CC"


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv", encoding="utf-8")
    prepas = pd.read_csv("preparatorias_yucatan.csv", encoding="utf-8")
    return localidades, prepas


localidades, prepas = cargar_datos()
lejanas = localidades[localidades["km_prepa"] > UMBRAL_KM].dropna(subset=["lat", "lon"])
prepas = prepas.dropna(subset=["lat", "lon"])

c1, c2, c3 = st.columns(3)
c1.metric(f"Localidades a más de {UMBRAL_KM} km", f"{len(lejanas):,}")
c2.metric("Jóvenes de 15 a 17 años en ellas", f"{int(lejanas['jovenes_15a17'].sum()):,}")
c3.metric("Preparatorias", f"{len(prepas):,}")

puntos = pd.concat(
    [
        pd.DataFrame({"lat": lejanas["lat"], "lon": lejanas["lon"], "color": ROJO, "tam": 300.0}),
        pd.DataFrame({"lat": prepas["lat"], "lon": prepas["lon"], "color": AZUL, "tam": 400.0}),
    ],
    ignore_index=True,
)
puntos["lat"] = puntos["lat"].astype(np.float64)
puntos["lon"] = puntos["lon"].astype(np.float64)

st.map(puntos, latitude="lat", longitude="lon", color="color", size="tam")
st.caption(
    f"🔴 Localidades a más de {UMBRAL_KM} km de una preparatoria · 🔵 Preparatorias. "
    "Distancias en línea recta."
)
