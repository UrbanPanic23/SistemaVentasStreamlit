"""Sistema de Ventas con Streamlit y SQLite.

Permite capturar ventas con seleccion de usuario y producto,
calculo automatico de subtotal/IVA, y consulta del historial
desde la base de datos local.

Ejecutar con:
    streamlit run sistema_ventas.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
from pathlib import Path

# ---------------------------------------------------------------------------
# Capa de datos
# ---------------------------------------------------------------------------

DB_PATH = Path("dbVentas.db")


def conexionBD():
    """Retorna una conexion a la base SQLite."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def crear_tabla():
    """Crea la tabla `ventas` si no existe."""
    try:
        conn = conexionBD()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ventas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario TEXT NOT NULL,
                    producto TEXT NOT NULL,
                    cantidad INTEGER,
                    p_unit REAL,
                    subtotal REAL,
                    total REAL
                )
                """
            )
    except sqlite3.Error as e:
        st.error(f"Error al crear la tabla: {e}")
    finally:
        try:
            conn.close()
        except UnboundLocalError:
            pass


def guarda_ventas(lista_datos):
    """Inserta una venta en la base de datos.

    Parameters
    ----------
    lista_datos : list
        [usuario, producto, cantidad, p_unit, subtotal, total]
    """
    try:
        conn = conexionBD()
        with conn:
            conn.execute(
                "INSERT INTO ventas (usuario, producto, cantidad, p_unit, subtotal, total) VALUES (?, ?, ?, ?, ?, ?)",
                lista_datos,
            )
    except sqlite3.Error as e:
        st.error(f"Error al guardar la venta: {e}")
        raise
    finally:
        try:
            conn.close()
        except UnboundLocalError:
            pass


def lee_ventas():
    """Retorna un DataFrame con todas las ventas registradas."""
    try:
        conn = conexionBD()
        df = pd.read_sql_query(
            "SELECT id, usuario, producto, cantidad, p_unit, subtotal, total FROM ventas ORDER BY id DESC",
            conn,
        )
        return df
    except sqlite3.Error as e:
        st.error(f"Error al leer las ventas: {e}")
        return pd.DataFrame()
    finally:
        try:
            conn.close()
        except UnboundLocalError:
            pass


# ---------------------------------------------------------------------------
# Activos fijos del negocio
# ---------------------------------------------------------------------------

USUARIOS = {
    "Usuario1": "img/Usuario1.jpeg",
    "Usuario2": "img/Usuario2.jpeg",
    "Usuario3": "img/Usuario3.jpeg",
    "Usuario4": "img/Usuario4.jpeg",
    "Usuario5": "img/Usuario5.jpeg",
}

PRODUCTOS = {
    "Producto1": 1000,
    "Producto2": 2000,
    "Producto3": 3000,
    "Producto4": 4000,
    "Producto5": 5000,
}

IVA = 0.16


# ---------------------------------------------------------------------------
# Interfaz de usuario
# ---------------------------------------------------------------------------

def render_formulario(col):
    """Renderiza el formulario de captura de ventas en la columna dada."""
    with col:
        usuario = st.selectbox(
            "Selecciona tu usuario:",
            list(USUARIOS.keys()),
            placeholder="Selecciona tu usuario",
            index=None,
        )

        producto = st.selectbox(
            "Producto:",
            list(PRODUCTOS.keys()),
            placeholder="Selecciona tu producto",
            index=None,
        )

        cantidad = st.number_input(
            "Cantidad:", min_value=1, max_value=10, value=1, step=1
        )

        precio_unitario = 0
        subtotal = 0
        total = 0

        if producto:
            precio_unitario = PRODUCTOS[producto]
            subtotal = precio_unitario * cantidad
            total = subtotal * (1 + IVA)

        st.write(f"**Precio Unitario:** ${precio_unitario:,.0f}")
        st.write(f"**Subtotal:** ${subtotal:,.0f}")
        st.write(f"**Total:** ${total:,.2f}")

        with st.form("form_compra", clear_on_submit=True, border=False):
            if st.form_submit_button("Realizar compra", help="Haz clic para confirmar compra"):
                if usuario and producto and cantidad > 0:
                    try:
                        guarda_ventas(
                            [usuario, producto, cantidad, precio_unitario, subtotal, total]
                        )
                        st.success(
                            f"Compra registrada: {usuario} - {producto} x{cantidad} = ${total:,.2f}"
                        )
                    except sqlite3.Error:
                        st.error("No se pudo registrar la compra. Revisa la consola.")
                else:
                    st.error("Completa todos los campos antes de realizar la compra.")

    return usuario  # devuelto para la imagen lateral


def render_historial():
    """Muestra el historial de ventas en un expander."""
    with st.expander("📊 Historial de ventas", expanded=False):
        df = lee_ventas()
        if df.empty:
            st.info("Todavia no hay ventas registradas.")
        else:
            st.dataframe(df, use_container_width=True)

            total_general = df["total"].sum()
            st.metric("Total general de ventas", f"${total_general:,.2f}")

            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    label="Descargar CSV",
                    data=df.to_csv(index=False, encoding="utf-8-sig"),
                    file_name="ventas_exportadas.csv",
                    mime="text/csv",
                )
            with col2:
                if st.button("Refrescar datos"):
                    st.rerun()


def render_imagen_usuario(col, usuario):
    """Muestra la imagen del usuario seleccionado."""
    with col:
        if usuario:
            st.image(USUARIOS[usuario], width=100, caption=usuario)


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    st.set_page_config(page_title="Sistema de Ventas", layout="wide")
    crear_tabla()

    st.title("🧾 Sistema de Ventas")
    st.sidebar.markdown("# Captura de ventas")
    st.sidebar.markdown("Usa el formulario central para registrar una venta.")

    col_logo, col_main, col_img = st.columns([1, 3, 1])

    with col_logo:
        try:
            st.image("img/logo.jpeg", width=150)
        except FileNotFoundError:
            st.warning("Logo no disponible")

    usuario_activo = render_formulario(col_main)
    render_imagen_usuario(col_img, usuario_activo)

    st.divider()
    render_historial()
