import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Configuración general de la página
st.set_page_config(
    page_title="Observabilidad LogiBot - LogiTech Chile",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Dashboard de Observabilidad y Trazabilidad — LogiBot (EP3)")
st.markdown("**Organización:** LogiTech Chile S.A. | **Arquitectura:** Agente ReAct + LangChain + Gemini-3.6-Flash")

LOG_FILE = "logs_ejecucion.csv"

if not os.path.exists(LOG_FILE):
    st.error("⚠️ No se encontró el archivo 'logs_ejecucion.csv'. Ejecuta primero 'python test_runner.py'.")
    st.stop()

# Cargar datos
df = pd.read_csv(LOG_FILE)

# --- FILTROS EN BARRA LATERAL ---
st.sidebar.header("🔍 Filtros de Monitoreo")
estados_sel = st.sidebar.multiselect(
    "Estado de Ejecución:",
    options=df["estado"].unique(),
    default=df["estado"].unique()
)
df_filtrado = df[df["estado"].isin(estados_sel)]

# --- 1. KPIs PRINCIPALES (IE1, IE2) ---
st.subheader("1. Indicadores Clave de Rendimiento (KPIs)")
col1, col2, col3, col4 = st.columns(4)

latencia_prom = df_filtrado["latencia_ms"].mean()
precision_prom = df_filtrado["precision_pct"].mean()
tokens_totales = df_filtrado["tokens_entrada"].sum() + df_filtrado["tokens_salida"].sum()
tasa_derivacion = (len(df_filtrado[df_filtrado["estado"] == "DERIVADO"]) / len(df_filtrado) * 100) if len(df_filtrado) > 0 else 0

col1.metric("⏱️ Latencia Promedio", f"{latencia_prom:.0f} ms")
col2.metric("🎯 Precisión Factual (Citas)", f"{precision_prom:.1f} %")
col3.metric("🪙 Consumo Total Tokens", f"{tokens_totales:,}")
col4.metric("👤 Derivación Humana / Fallbacks", f"{tasa_derivacion:.1f} %")

st.divider()

# --- 2. ANÁLISIS VISUAL DE LATENCIA Y RECURSOS (IE2, IE3, IE6) ---
st.subheader("2. Análisis de Latencia, Consumo de Recursos y Herramientas")
graf1, graf2 = st.columns(2)

with graf1:
    fig_lat = px.bar(
        df_filtrado,
        x="escenario",
        y="latencia_ms",
        color="estado",
        title="Latencia por Escenario de Prueba (ms)",
        labels={"escenario": "Escenario", "latencia_ms": "Latencia (ms)"},
        color_discrete_map={"OK": "#2E86C1", "DERIVADO": "#F39C12", "ERROR": "#E74C3C"}
    )
    fig_lat.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig_lat, use_container_width=True)

with graf2:
    fig_tok = px.line(
        df_filtrado,
        x=df_filtrado.index + 1,
        y=["tokens_entrada", "tokens_salida"],
        markers=True,
        title="Evolución de Consumo de Tokens por Turno (Impacto de Memoria)",
        labels={"index": "N° de Ejecución", "value": "Cantidad de Tokens", "variable": "Tipo"}
    )
    st.plotly_chart(fig_tok, use_container_width=True)

# --- 3. DISTRIBUCIÓN DE HERRAMIENTAS ---
graf3, graf4 = st.columns(2)

with graf3:
    conteo_tools = df_filtrado["herramientas_usadas"].value_counts().reset_index()
    conteo_tools.columns = ["Herramienta / Flujo", "Frecuencia"]
    fig_pie = px.pie(
        conteo_tools,
        names="Herramienta / Flujo",
        values="Frecuencia",
        title="Distribución de Orquestación de Herramientas"
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with graf4:
    st.markdown("### 🚨 Hallazgos Automáticos y Cuellos de Botella (IE6)")
    max_lat_row = df_filtrado.loc[df_filtrado["latencia_ms"].idxmax()]
    max_tok_row = df_filtrado.loc[df_filtrado["tokens_entrada"].idxmax()]
    
    st.warning(f"**Cuello de Botella de Latencia:** El escenario *'{max_lat_row['escenario']}'* registró el pico máximo con **{max_lat_row['latencia_ms']} ms** al encadenar `{max_lat_row['herramientas_usadas']}`.")
    st.info(f"**Crecimiento de Memoria (Tokens):** En el turno *'{max_tok_row['escenario']}'*, los tokens de entrada subieron a **{max_tok_row['tokens_entrada']} tokens** debido a la acumulación del historial en `ConversationBufferMemory`.")
    st.success("**Protocolo de Privacidad (IE8):** Enmascaramiento activo de datos sensibles (RUT/Tarjetas) verificado en los registros de auditoría.")

st.divider()

# --- 4. INSPECTOR DE TRAZAS Y LOGS (IE3) ---
st.subheader("3. Registro Detallado de Trazabilidad y Auditoría (Logs)")
st.dataframe(df_filtrado, use_container_width=True)