"""
app.py
======
Interfaz web con Streamlit para InventBot.

Funcionalidades:
  - Chat con el agente hibrido
  - Clasificacion de imagenes de productos
  - Visualizacion del inventario
  - Panel de metricas del sistema

Autor: Uriel Antonio Alvarez
Curso: MBIA2602 - Proyecto Final
"""

import os
import sys
import json
import base64
import requests
from io import BytesIO
from datetime import datetime

import streamlit as st
from PIL import Image

# Configuracion de pagina
st.set_page_config(
    page_title="InventBot - Asistente de Inventario",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# URL base de la API (usa localhost o la URL de Cloudflare)
API_BASE = os.getenv("API_URL", "http://localhost:5000")

# Estado de sesion para el chat
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def call_api(endpoint, method="GET", data=None, files=None):
    """Llama la API Flask."""
    url = "{}/{}".format(API_BASE, endpoint)
    try:
        if method == "POST":
            if files:
                resp = requests.post(url, files=files, timeout=10)
            else:
                resp = requests.post(url, json=data, timeout=10)
        else:
            resp = requests.get(url, timeout=10)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"error": "No se pudo conectar a la API. Asegurate de que Flask esta corriendo en {}".format(API_BASE)}
    except Exception as e:
        return {"error": str(e)}


def sidebar():
    """Panel lateral con info del sistema."""
    st.sidebar.title("InventBot")
    st.sidebar.markdown("*Asistente inteligente de inventario*")
    st.sidebar.divider()

    # Estado del sistema
    with st.sidebar.expander("Estado del Sistema"):
        health = call_api("health")
        if "error" not in health:
            st.success("API Online")
            st.write("Productos: {}".format(health.get("products_count", 0)))
            for svc, status in health.get("services", {}).items():
                st.write("- {}: {}".format(svc, status))
        else:
            st.error("API Offline")
            st.write(health["error"])

    st.sidebar.divider()
    st.sidebar.markdown("**Autor:** Uriel Antonio Alvarez")
    st.sidebar.markdown("**Curso:** MBIA2602")


def chat_interface():
    """Interfaz de chat con el agente."""
    st.subheader("Chat con InventBot")

    # Mostrar historial
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if "metadata" in msg and msg["metadata"]:
                st.caption("Intencion: {} | Capa: {}".format(
                    msg["metadata"].get("intent", "-"),
                    msg["metadata"].get("layer", "-")))

    # Input del usuario
    user_input = st.chat_input("Escribe tu consulta (ej: busca PLC, bajo stock, ayuda)...")

    if user_input:
        # Agregar mensaje usuario
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "metadata": {}
        })

        # Llamar al agente
        result = call_api("agent", "POST", {"text": user_input})

        if "error" in result:
            response_text = "Error: {}".format(result["error"])
            metadata = {}
        else:
            response_text = result.get("response", "Sin respuesta")
            metadata = {
                "intent": result.get("intent", "-"),
                "layer": result.get("layer", "-"),
                "action": result.get("action", "-"),
            }

        # Agregar respuesta del bot
        st.session_state.messages.append({
            "role": "assistant",
            "content": response_text,
            "metadata": metadata
        })

        # Recargar para mostrar
        st.rerun()


def vision_interface():
    """Interfaz de clasificacion de imagenes."""
    st.subheader("Clasificacion Visual de Productos")
    st.markdown("Sube una foto del producto y el sistema identificara su tipo.")

    uploaded_file = st.file_uploader(
        "Selecciona una imagen",
        type=["png", "jpg", "jpeg"],
        key="vision_uploader"
    )

    if uploaded_file is not None:
        img = Image.open(uploaded_file)
        col1, col2 = st.columns(2)

        with col1:
            st.image(img, caption="Imagen cargada", use_container_width=True)

        with col2:
            with st.spinner("Analizando imagen..."):
                files = {"image": ("image.png", uploaded_file.getvalue(), "image/png")}
                result = call_api("vision", "POST", files=files)

                if "error" in result:
                    st.error(result["error"])
                else:
                    clase = result.get("class", "desconocido")
                    conf = result.get("confidence", 0)
                    st.success("Tipo detectado: **{}**".format(clase.title()))
                    st.write("Confianza: {:.1f}%".format(conf * 100))

                    # Grafico de barras de probabilidades
                    probs = result.get("probabilities", {})
                    if probs:
                        import pandas as pd
                        df = pd.DataFrame({
                            "Tipo": list(probs.keys()),
                            "Probabilidad": [v * 100 for v in probs.values()]
                        }).sort_values("Probabilidad", ascending=False)
                        st.bar_chart(df.set_index("Tipo"))


def inventory_interface():
    """Interfaz de visualizacion del inventario."""
    st.subheader("Inventario de Productos")

    result = call_api("inventory")
    if "error" in result:
        st.error(result["error"])
        return

    products = result.get("products", [])

    # Filtros
    col1, col2 = st.columns(2)
    with col1:
        search = st.text_input("Buscar por nombre", "")
    with col2:
        types = sorted(set(p["type"] for p in products))
        selected_type = st.selectbox("Filtrar por tipo", ["Todos"] + types)

    # Filtrar
    filtered = products
    if search:
        filtered = [p for p in filtered if search.lower() in p["name"].lower()]
    if selected_type != "Todos":
        filtered = [p for p in filtered if p["type"] == selected_type]

    st.write("Mostrando {} de {} productos".format(len(filtered), len(products)))

    # Tabla
    if filtered:
        import pandas as pd
        df = pd.DataFrame(filtered)
        # Resaltar bajo stock
        def highlight_low(row):
            return ["background-color: #ffcccc" if row["quantity"] <= row["min_stock"] else ""] * len(row)
        st.dataframe(df.style.apply(highlight_low, axis=1), use_container_width=True)
    else:
        st.info("No se encontraron productos con esos filtros.")


def metrics_interface():
    """Panel de metricas del sistema."""
    st.subheader("Metricas del Sistema")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### NLP (TF-IDF + SVM)")
        st.write("- Accuracy: 69.3%")
        st.write("- Precision (macro): 69.9%")
        st.write("- Recall (macro): 69.3%")
        st.write("- F1-Score (macro): 68.7%")
        st.write("- Dataset: 750 ejemplos, 10 intenciones")

    with col2:
        st.markdown("### Vision (ResNet50)")
        st.write("- Accuracy: 80.7%")
        st.write("- Precision (macro): 81.1%")
        st.write("- Recall (macro): 80.4%")
        st.write("- F1-Score (macro): 80.3%")
        st.write("- Dataset: 480 imagenes, 6 clases")

    st.divider()
    st.markdown("### Arquitectura del Agente")
    st.write("""
    El agente hibrido coordina dos capas:
    - **Capa Reactiva**: Responde inmediatamente a saludos, despedidas y ayuda.
    - **Capa Deliberativa**: Analiza la intencion, extrae entidades, planifica la consulta
      al inventario MOCK y genera la respuesta contextualizada.
    """)


def main():
    sidebar()

    st.title("InventBot: Asistente Inteligente de Inventario")
    st.markdown("---")

    tabs = st.tabs(["Chat", "Clasificacion Visual", "Inventario", "Metricas"])

    with tabs[0]:
        chat_interface()
    with tabs[1]:
        vision_interface()
    with tabs[2]:
        inventory_interface()
    with tabs[3]:
        metrics_interface()


if __name__ == "__main__":
    main()
