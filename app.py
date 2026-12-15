import random
from datetime import date, timedelta
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Hotel Valle Dorado | Reservas",
    page_icon="🏨",
    layout="wide"
)

if "habitaciones" not in st.session_state:
    st.session_state.habitaciones = [
        {"id": "101", "tipo": "Suite Estándar", "capacidad": 2, "precio_noche": 180.0, "estado": "Disponible", "detalle": "Cama Queen, Wi-Fi alta velocidad, vista al jardín."},
        {"id": "102", "tipo": "Suite Estándar", "capacidad": 2, "precio_noche": 180.0, "estado": "Disponible", "detalle": "Cama Queen, escritorio ejecutivo, baño privado."},
        {"id": "201", "tipo": "Suite Ejecutiva", "capacidad": 3, "precio_noche": 280.0, "estado": "Disponible", "detalle": "Cama King, balcón privado, minibar y desayuno incluido."},
        {"id": "301", "tipo": "Suite Presidencial", "capacidad": 4, "precio_noche": 450.0, "estado": "Disponible", "detalle": "Dos ambientes, jacuzzi, terraza panorámica y servicio VIP."}
    ]

if "reservas" not in st.session_state:
    st.session_state.reservas = []

st.title("🏨 Hotel Valle Dorado")
st.caption("Sistema de Gestión y Reservas")
st.divider()

tab_reservar, tab_habitaciones, tab_panel = st.tabs([
    "📅 Nueva Reserva",
    "🛏️ Habitaciones y Tarifas",
    "📊 Panel de Administración"
])

with tab_reservar:
    st.subheader("Reserva tu estadía")
    disponibles = [h for h in st.session_state.habitaciones if h["estado"] == "Disponible"]

    if not disponibles:
        st.warning("Por el momento no hay habitaciones disponibles.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("Nombre completo del huésped", placeholder="Ej. Joaquin Bustamante")
            documento = st.text_input("DNI / Pasaporte", placeholder="Ej. 74859612")
            telefono = st.text_input("Teléfono / WhatsApp", placeholder="Ej. 999 888 777")

        with col2:
            opciones_hab = {
                f"Hab. {h['id']} - {h['tipo']} (S/ {h['precio_noche']:.2f}/noche)": h
                for h in disponibles
            }
            seleccion = st.selectbox("Selecciona una habitación", list(opciones_hab.keys()))
            hab_elegida = opciones_hab[seleccion]

            fecha_entrada = st.date_input("Fecha de entrada", value=date.today())
            fecha_salida = st.date_input("Fecha de salida", value=date.today() + timedelta(days=2))
            huespedes = st.number_input("Cantidad de huéspedes", min_value=1, max_value=hab_elegida["capacidad"], value=1)

        noches = (fecha_salida - fecha_entrada).days
        if noches <= 0:
            st.error("La fecha de salida debe ser al menos 1 día después de la fecha de entrada.")
        else:
            subtotal = noches * hab_elegida["precio_noche"]
            igv = subtotal * 0.18
            total = subtotal + igv

            st.info(
                f"**Resumen:** {noches} noche(s) en **{hab_elegida['tipo']}** | "
                f"Subtotal: S/ {subtotal:.2f} + IGV (18%): S/ {igv:.2f} = **Total: S/ {total:.2f}**"
            )

            if st.button("✅ Confirmar Reserva", type="primary"):
                if not nombre.strip() or not documento.strip():
                    st.warning("Ingresa al menos el nombre y el documento del huésped.")
                else:
                    codigo = f"HVD-{random.randint(10000, 99999)}"
                    st.session_state.reservas.append({
                        "Código": codigo,
                        "Huésped": nombre.strip(),
                        "Documento": documento.strip(),
                        "Teléfono": telefono.strip(),
                        "Habitación": f"{hab_elegida['id']} ({hab_elegida['tipo']})",
                        "Entrada": str(fecha_entrada),
                        "Salida": str(fecha_salida),
                        "Noches": noches,
                        "Total (S/)": round(total, 2)
                    })
                    for h in st.session_state.habitaciones:
                        if h["id"] == hab_elegida["id"]:
                            h["estado"] = "Ocupada"
                    st.success(f"¡Reserva confirmada! Código: **{codigo}**")
                    st.balloons()

with tab_habitaciones:
    st.subheader("Nuestras Habitaciones")
    cols = st.columns(2)
    for idx, hab in enumerate(st.session_state.habitaciones):
        with cols[idx % 2]:
            with st.container(border=True):
                st.markdown(f"### Habitación {hab['id']} — {hab['tipo']}")
                st.write(hab["detalle"])
                st.write(f"**Capacidad máxima:** {hab['capacidad']} personas")
                st.write(f"**Tarifa base:** S/ {hab['precio_noche']:.2f} por noche")
                if hab["estado"] == "Disponible":
                    st.success("Estado: Disponible")
                else:
                    st.error("Estado: Ocupada")

with tab_panel:
    st.subheader("Control de Ocupación y Reservas")
    total_habs = len(st.session_state.habitaciones)
    ocupadas = sum(1 for h in st.session_state.habitaciones if h["estado"] == "Ocupada")
    ingresos = sum(r["Total (S/)"] for r in st.session_state.reservas)

    m1, m2, m3 = st.columns(3)
    m1.metric("Habitaciones Disponibles", f"{total_habs - ocupadas} / {total_habs}")
    m2.metric("Habitaciones Ocupadas", ocupadas)
    m3.metric("Ingresos Registrados", f"S/ {ingresos:.2f}")

    st.divider()
    if st.session_state.reservas:
        st.dataframe(pd.DataFrame(st.session_state.reservas), use_container_width=True)
    else:
        st.write("Aún no hay reservas registradas.")