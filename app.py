import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

RADIO_TIERRA_KM = 6371.0
POBLACION_MINIMA = 200
COLORES = {
    "lejos": "#E03030",       # rojo: siguen lejos
    "acercada": "#2CA02C",    # verde: las acercó la prepa nueva
    "prepa": "#1F5FD6",       # azul: preparatorias existentes
    "nueva": "#F5C400",       # amarillo: prepa nueva
}


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv", encoding="utf-8")
    prepas = pd.read_csv("preparatorias_yucatan.csv", encoding="utf-8")
    localidades = localidades.dropna(subset=["lat", "lon", "km_prepa"])
    prepas = prepas.dropna(subset=["lat", "lon"])
    localidades["etiqueta"] = localidades["localidad"] + ", " + localidades["municipio"]
    return localidades, prepas


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta sobre la superficie de la Tierra, en km."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


localidades, prepas = cargar_datos()

radio = st.slider("Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5)

candidatas = localidades[localidades["poblacion"] >= POBLACION_MINIMA].sort_values("etiqueta")
eleccion = st.selectbox(
    f"¿En qué localidad pongo la prepa nueva? (solo de {POBLACION_MINIMA} habitantes o más)",
    candidatas["etiqueta"],
)
nueva = candidatas[candidatas["etiqueta"] == eleccion].iloc[0]

# Distancia de cada localidad a la prepa nueva; la nueva distancia es la menor de las dos.
km_a_nueva = haversine_km(localidades["lat"], localidades["lon"], nueva["lat"], nueva["lon"])
km_nuevo = np.minimum(localidades["km_prepa"], km_a_nueva)

lejos_hoy = localidades["km_prepa"] > radio
lejos_despues = km_nuevo > radio
acercadas = lejos_hoy & ~lejos_despues

jovenes_hoy = int(localidades.loc[lejos_hoy, "jovenes_15a17"].sum())
jovenes_despues = int(localidades.loc[lejos_despues, "jovenes_15a17"].sum())

c1, c2, c3 = st.columns(3)
c1.metric(f"Jóvenes lejos hoy (a más de {radio} km)", f"{jovenes_hoy:,}")
c2.metric("Jóvenes lejos con la prepa nueva", f"{jovenes_despues:,}")
c3.metric("Jóvenes que acercaste", f"{jovenes_hoy - jovenes_despues:,}")


def capa(df, color, tam):
    return pd.DataFrame({"lat": df["lat"], "lon": df["lon"], "color": color, "tam": tam})


# El orden importa: lo último se dibuja encima.
puntos = pd.concat(
    [
        capa(localidades[lejos_despues], COLORES["lejos"] + "80", 300.0),
        capa(prepas, COLORES["prepa"] + "CC", 400.0),
        capa(nueva.to_frame().T, COLORES["nueva"], 3500.0),
        capa(localidades[acercadas], COLORES["acercada"] + "E6", 1800.0),
    ],
    ignore_index=True,
)
puntos[["lat", "lon"]] = puntos[["lat", "lon"]].astype(np.float64)

st.map(puntos, latitude="lat", longitude="lon", color="color", size="tam", zoom=7)


def punto(color, texto):
    return (
        f'<span style="display:inline-block;width:12px;height:12px;border-radius:50%;'
        f'background:{color};margin:0 6px 0 14px;vertical-align:middle"></span>{texto}'
    )


st.markdown(
    "<div style='font-size:0.9rem'>"
    + punto(COLORES["lejos"], f"Siguen a más de {radio} km")
    + punto(COLORES["acercada"], "Las acercó la prepa nueva")
    + punto(COLORES["prepa"], "Preparatorias actuales")
    + punto(COLORES["nueva"], f"Prepa nueva en {eleccion}")
    + "</div>",
    unsafe_allow_html=True,
)
st.caption("Distancias en línea recta (fórmula de haversine), no por carretera.")
