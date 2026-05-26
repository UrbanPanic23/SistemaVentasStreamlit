# Sistema de Ventas con Streamlit y SQLite

Aplicacion web para captura y consulta de ventas construida con **Streamlit** y **SQLite**.

## Funcionalidades

- Formulario de captura con seleccion de usuario y producto
- Calculo automatico de subtotal e IVA (16 %)
- Persistencia en base de datos SQLite local
- Visualizacion del historial de ventas en tabla interactiva
- Exportacion a CSV
- Manejo de errores con retroalimentacion visual

## Requisitos

```
streamlit
pandas
numpy
```

## Uso

```bash
pip install -r requirements.txt
streamlit run sistema_ventas.py
```

## Estructura del proyecto

```
SistemaVentasStreamlit/
├── sistema_ventas.py   # Aplicacion principal
├── requirements.txt    # Dependencias
├── README.md           # Documentacion
├── dbVentas.db         # Base de datos (se crea al ejecutar)
└── img/                # Imagenes de usuarios y logo
```

## Mejoras respecto a la version original

- Corregido el typo `INSERt` → `INSERT`
- Manejo de excepciones con `try/except` en todas las operaciones de BD
- Bloque `if __name__ == "__main__"` para importacion segura
- Seccion "Historial de ventas" para consultar datos persistidos
- Exportacion a CSV
- Docstrings descriptivas en cada funcion
- Separacion de responsabilidades (datos / UI / entrada)
