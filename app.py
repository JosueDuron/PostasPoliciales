import streamlit as st
import json
import math
import folium
from streamlit_folium import st_folium
from streamlit_js_eval import get_geolocation

# ============================================
# CONFIGURACION DE LA PAGINA
# ============================================
st.set_page_config(
    page_title="Estaciones Policiales de Honduras",
    page_icon="",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ============================================
# ESTILOS CSS PERSONALIZADOS
# ============================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    .main-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(135deg, #1e3a5f 0%, #2c5282 100%);
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(30,58,95,0.3);
    }

    .main-header h1 {
        color: white !important;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }

    .main-header p {
        color: #e2e8f0 !important;
        font-size: 0.95rem;
        margin: 0.5rem 0 0 0;
    }

    .card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border-left: 4px solid #2c5282;
        transition: transform 0.2s ease;
    }

    .card:hover {
        transform: translateX(5px);
    }

    .card-rank {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        font-weight: 700;
        font-size: 0.9rem;
        margin-right: 12px;
    }

    .rank-1 { background: #fbbf24; color: #78350f; }
    .rank-2 { background: #94a3b8; color: #1e293b; }
    .rank-3 { background: #cd7f32; color: white; }

    .distance-badge {
        background: #1e3a5f;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }

    .tipo-badge {
        background: #e0f2fe;
        color: #0369a1;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }

    .info-box {
        background: #f0f7ff;
        border: 1px solid #bfdbfe;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }

    .stButton > button {
        background: linear-gradient(135deg, #1e3a5f 0%, #2c5282 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 0.6rem 2rem !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(30,58,95,0.3) !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(30,58,95,0.4) !important;
    }

    .footer {
        text-align: center;
        padding: 1rem;
        color: #64748b;
        font-size: 0.85rem;
        margin-top: 2rem;
        border-top: 1px solid #e2e8f0;
    }

    .stats-box {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        text-align: center;
        border: 1px solid #bae6fd;
    }

    .stats-number {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0369a1;
    }

    .stats-label {
        font-size: 0.8rem;
        color: #64748b;
    }

    /* Boton "Usar mi ubicacion actual": escopado al contenedor real de Streamlit
       (st.container(key="geo_container")), por lo que este CSS si aplica,
       a diferencia del enfoque anterior que vivia en un iframe aislado. */
    .st-key-geo_container button {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.5rem !important;
        box-shadow: 0 4px 15px rgba(5,150,105,0.3) !important;
        transition: all 0.25s ease !important;
    }

    .st-key-geo_container button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(5,150,105,0.4) !important;
        color: white !important;
        border: none !important;
    }

    .st-key-geo_container button:active {
        transform: translateY(0);
    }

    .st-key-geo_container button p {
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# FUNCION HAVERSINE
# ============================================
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ============================================
# CARGAR ESTACIONES
# ============================================
@st.cache_data
def cargar_estaciones():
    with open("estaciones.json", "r", encoding="utf-8") as f:
        return json.load(f)

estaciones = cargar_estaciones()

# ============================================
# HEADER
# ============================================
st.markdown("""
<div class="main-header">
    <h1>Estaciones Policiales de Honduras</h1>
    <p>Encuentra las estaciones policiales mas cercanas a tu ubicacion</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# ESTADISTICAS RAPIDAS
# ============================================
from collections import Counter
ciudades_count = Counter([e['ciudad'] for e in estaciones])

cols_stats = st.columns(4)
with cols_stats[0]:
    st.markdown(f'<div class="stats-box"><div class="stats-number">{len(estaciones)}</div><div class="stats-label">Estaciones</div></div>', unsafe_allow_html=True)
with cols_stats[1]:
    st.markdown(f'<div class="stats-box"><div class="stats-number">{ciudades_count["Tegucigalpa"]}</div><div class="stats-label">Tegucigalpa</div></div>', unsafe_allow_html=True)
with cols_stats[2]:
    st.markdown(f'<div class="stats-box"><div class="stats-number">{ciudades_count["San Pedro Sula"]}</div><div class="stats-label">San Pedro Sula</div></div>', unsafe_allow_html=True)
with cols_stats[3]:
    st.markdown(f'<div class="stats-box"><div class="stats-number">{len(ciudades_count)}</div><div class="stats-label">Ciudades</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================
# GEOLOCALIZACION DEL NAVEGADOR
# ============================================
st.subheader("Tu ubicacion")

if "geo_intentos" not in st.session_state:
    st.session_state["geo_intentos"] = 0
if "geo_solicitada" not in st.session_state:
    st.session_state["geo_solicitada"] = False

with st.container(key="geo_container"):
    if st.button("Usar mi ubicacion actual", key="btn_geo", use_container_width=True):
        st.session_state["geo_intentos"] += 1
        st.session_state["geo_solicitada"] = True

    if st.session_state["geo_solicitada"]:
        with st.spinner("Obteniendo ubicacion del navegador..."):
            ubicacion = get_geolocation(component_key=f"geo_read_{st.session_state['geo_intentos']}")

        if ubicacion is not None:
            st.session_state["geo_solicitada"] = False

            if "error" in ubicacion:
                codigo_error = ubicacion["error"].get("code")
                mensajes_error = {
                    0: "Tu navegador no soporta geolocalizacion.",
                    1: "Permiso denegado. Activa la ubicacion en tu navegador para este sitio.",
                    2: "Informacion de ubicacion no disponible en este momento.",
                    3: "Tiempo de espera agotado al buscar tu ubicacion.",
                }
                st.error(mensajes_error.get(codigo_error, "No se pudo obtener tu ubicacion."))
            else:
                coords = ubicacion["coords"]
                st.session_state["lat_input"] = coords["latitude"]
                st.session_state["lon_input"] = coords["longitude"]
                st.session_state["geo_precision"] = coords.get("accuracy")
                st.rerun()

if st.session_state.get("geo_precision") is not None:
    st.success(
        f"Ubicacion detectada. Precision aproximada: {st.session_state['geo_precision']:.0f} metros."
    )

st.markdown("<br>", unsafe_allow_html=True)

# ============================================
# PANEL DE ENTRADA MANUAL
# ============================================
st.subheader("O ingresa coordenadas manualmente")

with st.container():
    col1, col2 = st.columns(2)

    default_lat = st.session_state.get("lat_input", 14.0723)
    default_lon = st.session_state.get("lon_input", -87.1921)

    with col1:
        lat = st.number_input(
            "Latitud",
            value=float(default_lat),
            format="%.6f",
            step=0.0001,
            help="Ejemplo Tegucigalpa: 14.0723",
            key="lat_input"
        )

    with col2:
        lon = st.number_input(
            "Longitud",
            value=float(default_lon),
            format="%.6f",
            step=0.0001,
            help="Ejemplo Tegucigalpa: -87.1921",
            key="lon_input"
        )

    # Coordenadas de ejemplo
    with st.expander("Ver coordenadas de ejemplo"):
        ejemplos = {
            "Tegucigalpa (Centro)": (14.0723, -87.1921),
            "Tegucigalpa (Kennedy)": (14.06497, -87.18003),
            "Tegucigalpa (Las Ayestas)": (14.10182, -87.22007),
            "San Pedro Sula (Centro)": (15.5042, -88.0250),
            "San Pedro Sula (Chamelecon)": (15.38333, -88.01667),
            "San Pedro Sula (Calpules)": (15.4692, -87.9642),
            "La Ceiba": (15.7835, -86.7922),
            "Comayagua": (14.4604, -87.6423),
            "Choluteca": (13.3007, -87.1908),
            "Roatan": (16.3400, -86.5300),
            "Santa Rosa de Copan": (14.7667, -88.7833),
            "Danli": (14.0333, -86.5833),
        }

        cols = st.columns(2)
        for i, (nombre, (lat_ej, lon_ej)) in enumerate(ejemplos.items()):
            with cols[i % 2]:
                if st.button(f"{nombre}", key=f"btn_{i}", use_container_width=True):
                    st.session_state["lat_input"] = lat_ej
                    st.session_state["lon_input"] = lon_ej
                    st.rerun()

# Filtro por ciudad
st.markdown("<br>", unsafe_allow_html=True)
col_filter, col_btn = st.columns([2, 1])
with col_filter:
    ciudad_filtro = st.selectbox(
        "Filtrar por ciudad (opcional)",
        ["Todas"] + sorted(list(ciudades_count.keys())),
        index=0
    )

with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    buscar = st.button("Buscar Estaciones Cercanas", use_container_width=True)

# ============================================
# LOGICA PRINCIPAL
# ============================================
if buscar:
    resultados = []
    for est in estaciones:
        dist = haversine(lat, lon, est["lat"], est["lon"])
        resultados.append({**est, "distancia_km": dist})

    resultados.sort(key=lambda x: x["distancia_km"])

    if ciudad_filtro != "Todas":
        resultados = [r for r in resultados if r["ciudad"] == ciudad_filtro]

    top3 = resultados[:3]

    st.markdown("---")
    st.subheader("Las 3 estaciones mas cercanas")

    for i, r in enumerate(top3, 1):
        rank_class = f"rank-{i}"
        telefono_html = f'<div style="font-size:0.8rem; color:#059669;">Tel: {r["telefono"]}</div>' if r.get("telefono") else ""

        card_html = (
            f'<div class="card">'
            f'<div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">'
            f'<div style="display:flex; align-items:center;">'
            f'<span class="card-rank {rank_class}">{i}</span>'
            f'<div>'
            f'<div style="font-weight:700; font-size:1.05rem; color:#1e293b;">{r["nombre"]}</div>'
            f'<div style="font-size:0.85rem; color:#64748b;">{r["direccion"]}</div>'
            f'<div style="font-size:0.8rem; color:#94a3b8; margin-top:2px;">'
            f'<span class="tipo-badge">{r["tipo"]}</span>&nbsp;&nbsp;'
            f'Coord: {r["lat"]:.4f}, {r["lon"]:.4f}&nbsp;&nbsp;Ciudad: {r["ciudad"]}'
            f'</div>'
            f'{telefono_html}'
            f'</div>'
            f'</div>'
            f'<span class="distance-badge">{r["distancia_km"]:.2f} km</span>'
            f'</div>'
            f'</div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)


    # ============================================
    # MAPA INTERACTIVO
    # ============================================
    st.markdown("---")
    st.subheader("Mapa de ubicaciones")

    m = folium.Map(location=[lat, lon], zoom_start=12, tiles="CartoDB positron")

    # Marcador del usuario dibujado con un DivIcon (HTML/CSS puro), en vez de
    # un icono de una fuente externa (FontAwesome) que podia no cargar o no
    # existir en el set del prefijo usado, dejando el marcador invisible.
    usuario_icon_html = (
        '<div style="position:relative; width:34px; height:34px;">'
        '<div style="position:absolute; top:0; left:0; width:34px; height:34px; '
        'background:rgba(37,99,235,0.25); border-radius:50%;"></div>'
        '<div style="position:absolute; top:8px; left:8px; width:18px; height:18px; '
        'background:#2563eb; border:3px solid white; border-radius:50%; '
        'box-shadow:0 2px 6px rgba(0,0,0,0.45);"></div>'
        '</div>'
    )

    folium.Marker(
        location=[lat, lon],
        popup="Tu ubicacion",
        tooltip="Tu ubicacion",
        icon=folium.DivIcon(html=usuario_icon_html, icon_size=(34, 34), icon_anchor=(17, 17))
    ).add_to(m)

    folium.Circle(
        location=[lat, lon],
        radius=5000,
        popup="Radio de 5 km",
        color="#3b82f6",
        fill=True,
        fill_color="#3b82f6",
        fill_opacity=0.1
    ).add_to(m)

    colores_top = ["red", "orange", "green"]
    iconos_tipo = {
        "Posta Policial": "shield",
        "Distrito Policial": "building",
        "Jefatura Metropolitana": "star",
        "Jefatura Departamental": "star",
        "Jefatura Nacional": "star",
        "UMEP": "home",
        "Investigacion": "search",
        "Estacion": "shield"
    }

    for i, r in enumerate(top3):
        icono = iconos_tipo.get(r["tipo"], "shield")
        folium.Marker(
            location=[r["lat"], r["lon"]],
            popup=f"""
                <b>#{i+1} {r['nombre']}</b><br>
                {r['direccion']}<br>
                Tipo: {r['tipo']}<br>
                Distancia: {r['distancia_km']:.2f} km
            """,
            tooltip=f"#{i+1} {r['nombre']} ({r['distancia_km']:.2f} km)",
            icon=folium.Icon(color=colores_top[i], icon=icono, prefix="fa")
        ).add_to(m)

    folium.PolyLine(
        locations=[[lat, lon], [top3[0]["lat"], top3[0]["lon"]]],
        color="#ef4444",
        weight=3,
        dash_array="10, 10",
        popup=f"Distancia: {top3[0]['distancia_km']:.2f} km"
    ).add_to(m)

    st_folium(m, width=700, height=450, returned_objects=[])

    # ============================================
    # TABLA COMPLETA
    # ============================================
    st.markdown("---")
    st.subheader("Todas las estaciones ordenadas por distancia")

    datos_tabla = []
    for idx, r in enumerate(resultados, 1):
        datos_tabla.append({
            "#": idx,
            "Estacion": r["nombre"],
            "Tipo": r["tipo"],
            "Ciudad": r["ciudad"],
            "Distancia (km)": f"{r['distancia_km']:.2f}",
            "Telefono": r.get("telefono", "—"),
            "Latitud": r["lat"],
            "Longitud": r["lon"]
        })

    st.dataframe(
        datos_tabla,
        use_container_width=True,
        hide_index=True,
        column_config={
            "#": st.column_config.NumberColumn("#", width="small"),
            "Estacion": st.column_config.TextColumn("Estacion", width="large"),
            "Tipo": st.column_config.TextColumn("Tipo", width="small"),
            "Ciudad": st.column_config.TextColumn("Ciudad", width="medium"),
            "Distancia (km)": st.column_config.TextColumn("Distancia KM", width="small"),
            "Telefono": st.column_config.TextColumn("Telefono", width="small"),
        }
    )

else:
    st.markdown("---")
    st.info("Ingresa tus coordenadas manualmente o presiona **Usar mi ubicacion actual** para encontrar las estaciones mas cercanas.")

    st.subheader("Mapa de todas las estaciones")

    avg_lat = sum(e["lat"] for e in estaciones) / len(estaciones)
    avg_lon = sum(e["lon"] for e in estaciones) / len(estaciones)

    m = folium.Map(location=[avg_lat, avg_lon], zoom_start=7, tiles="CartoDB positron")

    colores_ciudad = {
        "Tegucigalpa": "darkblue",
        "San Pedro Sula": "darkred",
        "La Ceiba": "darkgreen",
        "Comayagua": "purple",
        "Choluteca": "orange"
    }

    for est in estaciones:
        color = colores_ciudad.get(est["ciudad"], "gray")
        folium.Marker(
            location=[est["lat"], est["lon"]],
            popup=f"""
                <b>{est['nombre']}</b><br>
                {est['direccion']}<br>
                Tipo: {est['tipo']}<br>
                Ciudad: {est['ciudad']}
            """,
            tooltip=est["nombre"],
            icon=folium.Icon(color=color, icon="shield", prefix="fa")
        ).add_to(m)

    st_folium(m, width=700, height=450, returned_objects=[])

    st.markdown("---")
    st.subheader("Estaciones disponibles por ciudad")

    for ciudad in sorted(ciudades_count.keys()):
        with st.expander(f"{ciudad} ({ciudades_count[ciudad]} estaciones)"):
            est_ciudad = [e for e in estaciones if e["ciudad"] == ciudad]
            for est in est_ciudad:
                tel = f" &nbsp; Tel: {est['telefono']}" if est.get("telefono") else ""
                card_html = (
                    f'<div class="card" style="border-left-color:#64748b; padding:0.8rem;">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:5px;">'
                    f'<div>'
                    f'<div style="font-weight:600; color:#1e293b; font-size:0.95rem;">{est["nombre"]}</div>'
                    f'<div style="font-size:0.8rem; color:#64748b;">'
                    f'{est["direccion"]}<br>'
                    f'<span class="tipo-badge">{est["tipo"]}</span>&nbsp;&nbsp;Coord: {est["lat"]:.4f}, {est["lon"]:.4f}{tel}'
                    f'</div>'
                    f'</div>'
                    f'</div>'
                    f'</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

# ============================================
# FOOTER
# ============================================
st.markdown("""
<div class="footer">
    Proyecto de Servicio Publico en la Nube - Honduras<br>
    <span style="font-size:0.75rem;">Datos basados en informacion publica de la Policia Nacional de Honduras y OpenStreetMap</span>
</div>
""", unsafe_allow_html=True)
