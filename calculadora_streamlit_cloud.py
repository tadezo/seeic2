# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from io import BytesIO
from pathlib import Path

st.set_page_config(
    page_title="Herramienta de evaluación de equipamiento médico",
    layout="wide"
)


# ============================================================
# LOGO / IMAGEN DE CABECERA
# ============================================================

def mostrar_logo_seeic():
    """
    Muestra el logo si existe en la carpeta de la aplicación.
    Busca varias rutas para evitar que falle al ejecutar Streamlit desde otra carpeta.
    """
    posibles_rutas = [
        Path(__file__).parent / "apple-touch-icon.png",
        Path(__file__).parent / "logo.png",
        Path("apple-touch-icon.png"),
        Path("logo.png"),
        Path("/mnt/data/apple-touch-icon.png"),
    ]
    for ruta in posibles_rutas:
        if ruta.exists():
            st.image(str(ruta), width=120)
            return
    st.caption("Logo no encontrado. Coloca apple-touch-icon.png en la misma carpeta que calculadora.py.")


def rerun_app():
    """Reinicia la app de forma compatible con distintas versiones de Streamlit."""
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()


mostrar_logo_seeic()


# ============================================================
# AYUDAS Y ESCALAS SEEIC VISIBLES SIN REPETICIONES
# ============================================================

def mostrar_escala(titulo, texto, key=None):
    """Muestra una escala una sola vez, dentro de un desplegable."""
    with st.expander(titulo, expanded=False):
        st.markdown(texto)


ESCALA_CCV_TEXTO = """
**Escala real usada por esta calculadora para corregir la vida útil efectiva:**

| Valor seleccionado | Impacto aplicado | Cómo interpretarlo |
|---|---:|---|
| Muy favorable | +15 % | Alarga la vida útil estimada. |
| Favorable | +10 % | Mejora la previsión de vida útil. |
| Ligeramente favorable | +5 % | Mejora ligera. |
| Normal | 0 % | No modifica la VUT inicial. |
| Ligeramente desfavorable | -5 % | Reduce ligeramente la vida útil. |
| Desfavorable | -10 % | Reduce la vida útil. |
| Muy desfavorable | -20 % | Reduce de forma importante la vida útil. |

La calculadora suma los impactos de todos los factores SEEIC y aplica ese porcentaje sobre la **VUT inicial**.
"""

ESCALA_IRE_TEXTO = """
**Escala real usada por esta calculadora en IRE:**

Los campos **E, P, I, C, D, Hd, DF y NU** se introducen de **0 a 10**.

| Rango | Interpretación práctica |
|---:|---|
| 0 | Sin impacto o no aplicable. |
| 1 - 2 | Impacto muy bajo. |
| 3 - 4 | Impacto bajo. |
| 5 - 6 | Impacto medio. |
| 7 - 8 | Impacto alto. |
| 9 - 10 | Impacto crítico o máxima necesidad. |

El código pondera más el **estado del equipo (E)** que el resto de variables. Los componentes económicos **cM** y **dcM** se calculan automáticamente desde los importes introducidos.
"""

ESCALA_ISET_TEXTO = """
**Escala real usada por esta calculadora en ISET / ISA:**

- Los campos de impacto clínico, asistencial, seguridad, innovación, equidad, sostenibilidad e impacto social se introducen de **0 a 10**.
- En esta versión del código, **valores altos aumentan el índice final** y por tanto aumentan la prioridad relativa.
- Los importes económicos se introducen como valores numéricos reales, no como escala.

La calculadora suma tres bloques: **VSTE + ISA + VPS = ISET**.
"""

ESCALA_PRIORIDAD_TEXTO = """
**Escala real usada por esta calculadora para IPS / IPA / IPI:**

La fórmula del código es: **Índice = VSTE + VSA + VPS**.

| Resultado del índice | Interpretación usada por el código |
|---:|---|
| < 100 | Prioridad baja |
| 100 - 199 | Prioridad media |
| 200 - 299 | Prioridad alta |
| ≥ 300 | Prioridad muy alta |

La guía plantea que estos índices sirvan para ordenar decisiones de sustitución, ampliación o innovación. En esta calculadora se usan directamente los valores sintéticos que introduces.
"""

ESCALA_IDONEIDAD_TEXTO = """
**Escala SEEIC de idoneidad para el propósito:**

En la guía, operación, mantenibilidad y función se valoran con una escala de **-2 a +2**:

| Valor | Significado |
|---:|---|
| +2 | Muy por encima del rendimiento, mantenimiento o función requerida. |
| +1 | Por encima del nivel requerido. |
| 0 | Corresponde al desempeño requerido. |
| -1 | Por debajo del nivel requerido. Requiere acción. |
| -2 | Muy por debajo del nivel requerido. Requiere actuación importante, mejora, retirada o sustitución. |

La guía indica que una puntuación **-1 o -2** en operación, mantenibilidad o función obliga a plantear acción: restaurar, mantener/actualizar/mejorar, retirar o reemplazar el activo.
"""

ESCALA_RIESGO_TEXTO = """
**Escala SEEIC de riesgo crítico para activos:**

La guía usa una matriz basada en **probabilidad** y **consecuencia**, con niveles de riesgo de **Nivel 1 a Nivel 4**:

| Nivel | Interpretación |
|---|---|
| Nivel 1 | Riesgo más alto. Actuación prioritaria. |
| Nivel 2 | Riesgo alto. Requiere control. |
| Nivel 3 | Riesgo moderado. Requiere seguimiento. |
| Nivel 4 | Riesgo más bajo. Seguimiento ordinario. |

Probabilidad: **Inusual, Poco probable, Posible, Probable, Casi segura**.
Consecuencia: **Insignificante, Menor, Moderada, Importante, Extrema**.

Esta versión adapta la pestaña a esa matriz de la guía, en lugar de usar solo una multiplicación 1-5.
"""


# ============================================================
# CRITERIOS / DESCRIPCIONES PARA EXPORTAR EN EXCEL
# ============================================================

CRITERIO_CCV_SEEIC = (
    "La vida útil efectiva se obtiene corrigiendo la VUT inicial con los factores SEEIC: "
    "Muy favorable +15%, Favorable +10%, Ligeramente favorable +5%, Normal 0%, "
    "Ligeramente desfavorable -5%, Desfavorable -10%, Muy desfavorable -20%. "
    "Si el impacto total es menor de -20% se marca alerta para evaluación de riesgos/reemplazo; "
    "si es positivo se considera vida útil extendida."
)

CRITERIO_IRE_SEEIC = (
    "La puntuación IRE ordena necesidades de financiación/sustitución según estado, prioridad, impacto, "
    "criticidad, disponibilidad, horas, dificultad de financiación, necesidad de uso y factores económicos cM/dcM. "
    "En esta calculadora, valores más altos indican mayor prioridad relativa."
)

CRITERIO_ISET_SEEIC = (
    "El ISET combina VSTE + ISA + VPS. En esta calculadora, valores más altos aumentan la prioridad relativa "
    "del equipo dentro de la comparación."
)

CRITERIO_PRIORIDAD_SEEIC = (
    "La prioridad estratégica se calcula con IPS, IPA e IPI. En esta calculadora, valores altos indican mayor "
    "urgencia o relevancia estratégica de actuación."
)

CRITERIO_IDONEIDAD_SEEIC = (
    "La idoneidad para el propósito usa la escala SEEIC -2 a +2 en operación, mantenibilidad y función: "
    "+2 muy por encima del requisito, +1 por encima, 0 adecuado, -1 por debajo y -2 muy por debajo. "
    "La guía indica que -1 o -2 requieren acción sobre el activo."
)

CRITERIO_RIESGO_SEEIC = (
    "El riesgo se clasifica con matriz SEEIC de probabilidad y consecuencia. Nivel 1 es el riesgo más alto "
    "y requiere actuación prioritaria; Nivel 4 es el riesgo más bajo y requiere seguimiento ordinario."
)


def ayuda_input_indicador(clave, etiqueta, tipo):
    """Texto visible para que un usuario nuevo sepa qué poner en cada campo de indicadores."""
    unidades = {
        "n": "Introduce un recuento: número de órdenes de trabajo, equipos, avisos o intervenciones.",
        "h": "Introduce horas acumuladas del periodo de análisis seleccionado.",
        "d": "Introduce días acumulados del periodo de análisis seleccionado.",
        "eur": "Introduce importe económico en euros correspondiente al periodo de análisis.",
        "eur_h": "Introduce coste unitario por hora en euros/hora.",
    }
    texto_base = unidades.get(tipo, "Introduce el valor numérico necesario para aplicar la fórmula.")
    etiqueta_l = etiqueta.lower()
    if "planific" in etiqueta_l:
        detalle = "Corresponde a lo previsto/programado en el PIMP o planificación del servicio."
    elif "realiz" in etiqueta_l or "cerrad" in etiqueta_l:
        detalle = "Corresponde a actuaciones realmente ejecutadas o cerradas en el periodo."
    elif "garant" in etiqueta_l:
        detalle = "Cuenta solo equipos o reparaciones cubiertos por garantía."
    elif "extern" in etiqueta_l or "sta" in etiqueta_l or "sat" in etiqueta_l:
        detalle = "Cuenta actividad realizada por servicio técnico autorizado, proveedor o empresa externa."
    elif "intern" in etiqueta_l or "técnico" in etiqueta_l or "tecnico" in etiqueta_l:
        detalle = "Cuenta actividad realizada por personal interno del servicio."
    elif "plazo" in etiqueta_l:
        detalle = "Cuenta solo las órdenes que cumplen el plazo definido en contrato o procedimiento."
    elif "parada" in etiqueta_l or "inactividad" in etiqueta_l:
        detalle = "Registra tiempo en que el PSANI no estuvo disponible por la causa indicada."
    elif "coste" in etiqueta_l or "gasto" in etiqueta_l or "importe" in etiqueta_l:
        detalle = "Usa el coste acumulado de la partida indicada, manteniendo siempre el mismo periodo para comparar."
    else:
        detalle = "Debe corresponder al mismo periodo y ámbito indicados arriba para que el indicador sea comparable."
    return f"Qué poner: {texto_base} {detalle}"


def ayuda_resultado_indicador(codigo):
    regla = ESTANDARES_INDICADORES_SEEIC.get(codigo) or ESTANDARES_MULTI_INDICADORES_SEEIC.get(codigo)
    if not regla:
        return "Este indicador queda registrado con su fórmula y unidad. La guía no fija un umbral numérico específico en esta calculadora."
    return f"Al añadir el indicador, el Excel comparará el resultado con este criterio: {regla['texto']}"

# ============================================================
# LISTADO DE DISPOSITIVOS DESDE EXCEL
# ============================================================

@st.cache_data
def cargar_dispositivos_desde_excel():
    """
    Lee SIEMPRE los dispositivos desde equipos.xlsx dentro del repositorio.

    Compatible con Streamlit Cloud:
    - Busca equipos.xlsx en la misma carpeta que este archivo calculadora.py.
    - También prueba el directorio actual por si Streamlit se ejecuta desde otra ruta.
    - No usa lista alternativa ni equipos inventados.
    - Si falla, muestra un mensaje claro y detiene la app.
    """
    posibles_rutas = [
        Path(__file__).parent / "equipos.xlsx",
        Path.cwd() / "equipos.xlsx",
    ]

    ruta_excel = next((ruta for ruta in posibles_rutas if ruta.exists()), None)

    if ruta_excel is None:
        st.error(
            "No se ha encontrado el archivo equipos.xlsx en el repositorio. "
            "Súbelo a GitHub en la misma carpeta que calculadora.py."
        )
        st.stop()

    try:
        df_equipos = pd.read_excel(ruta_excel, engine="openpyxl")
    except Exception:
        st.error(
            "No se ha podido leer el archivo equipos.xlsx. "
            "Comprueba que sea un Excel válido (.xlsx) y que openpyxl esté en requirements.txt."
        )
        st.stop()

    df_equipos.columns = df_equipos.columns.astype(str).str.strip()

    columnas_validas = [
        "Dispositivo",
        "Equipo",
        "Nombre equipo",
        "Nombre del equipo",
        "Nombre",
        "Descripcion",
        "Descripción",
    ]

    columna_dispositivo = next(
        (columna for columna in columnas_validas if columna in df_equipos.columns),
        None,
    )

    if columna_dispositivo is None:
        st.error(
            "equipos.xlsx se ha leído, pero no contiene una columna válida. "
            "La columna debe llamarse Dispositivo, Equipo, Nombre equipo, Nombre del equipo, "
            "Nombre, Descripcion o Descripción."
        )
        st.stop()

    dispositivos = (
        df_equipos[columna_dispositivo]
        .dropna()
        .astype(str)
        .str.strip()
        .tolist()
    )

    dispositivos = [dispositivo for dispositivo in dispositivos if dispositivo]
    dispositivos = sorted(list(dict.fromkeys(dispositivos)))

    if len(dispositivos) == 0:
        st.error(
            "equipos.xlsx se ha leído, pero la columna de dispositivos está vacía."
        )
        st.stop()

    return dispositivos

def seleccionar_dispositivo(key):
    dispositivos = cargar_dispositivos_desde_excel()
    return st.selectbox(
        "Dispositivo",
        dispositivos,
        key=key
    )

# ============================================================
# ESTADOS DE SESIÓN
# ============================================================

if "tabla_ccv" not in st.session_state:
    st.session_state.tabla_ccv = []

if "tabla_ire" not in st.session_state:
    st.session_state.tabla_ire = []

if "tabla_iset" not in st.session_state:
    st.session_state.tabla_iset = []

if "tabla_prioridad" not in st.session_state:
    st.session_state.tabla_prioridad = []

if "tabla_idoneidad" not in st.session_state:
    st.session_state.tabla_idoneidad = []

if "tabla_riesgo" not in st.session_state:
    st.session_state.tabla_riesgo = []

if "tabla_indicadores" not in st.session_state:
    st.session_state.tabla_indicadores = []

if not isinstance(st.session_state.tabla_ccv, list):
    st.session_state.tabla_ccv = []

if not isinstance(st.session_state.tabla_ire, list):
    st.session_state.tabla_ire = []

if not isinstance(st.session_state.tabla_iset, list):
    st.session_state.tabla_iset = []

if not isinstance(st.session_state.tabla_prioridad, list):
    st.session_state.tabla_prioridad = []

if not isinstance(st.session_state.tabla_idoneidad, list):
    st.session_state.tabla_idoneidad = []

if not isinstance(st.session_state.tabla_riesgo, list):
    st.session_state.tabla_riesgo = []

if not isinstance(st.session_state.tabla_indicadores, list):
    st.session_state.tabla_indicadores = []

def asegurar_columnas_descripcion(df, nombre_hoja):
    """
    Garantiza que TODOS los Excel exportados incluyan columnas explicativas.

    Motivo: si la tabla acumulada ya tenía filas calculadas con una versión anterior
    de la app, esas filas no traen las columnas nuevas. Esta función las crea justo
    antes de exportar, para que el Excel siempre las muestre.
    """
    df = df.copy()

    if "Estándar_guía_SEEIC" not in df.columns:
        df["Estándar_guía_SEEIC"] = ""

    if "Descripción_resultado" not in df.columns:
        df["Descripción_resultado"] = ""

    # Rellena descripciones vacías según la hoja/resultado disponible.
    for idx, fila in df.iterrows():
        descripcion_actual = str(fila.get("Descripción_resultado", "")).strip()
        if descripcion_actual and descripcion_actual.lower() != "nan":
            continue

        if nombre_hoja == "Resultados_CCV":
            estado = fila.get("Estado_SEEIC", "")
            impacto = fila.get("Impacto_total_porcentaje", 0)
            try:
                df.at[idx, "Descripción_resultado"] = describir_estado_ccv(estado, impacto)
                df.at[idx, "Estándar_guía_SEEIC"] = "Impacto SEEIC: >0 vida útil extendida; -20 a 0 normal; < -20 alerta para reemplazo."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado CCV calculado. Revisar coste de ciclo de vida, vida útil efectiva y estado SEEIC."

        elif nombre_hoja == "Resultados_IRE":
            try:
                df.at[idx, "Descripción_resultado"] = describir_ire(float(fila.get("IRE", 0)))
                df.at[idx, "Estándar_guía_SEEIC"] = "Escala IRE del código: mayor puntuación implica mayor prioridad relativa de financiación."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado IRE calculado. Mayor valor implica mayor prioridad relativa."

        elif nombre_hoja == "Resultados_ISET_ISA":
            try:
                df.at[idx, "Descripción_resultado"] = describir_iset(float(fila.get("ISET", 0)))
                df.at[idx, "Estándar_guía_SEEIC"] = "ISET del código: suma de VSTE, ISA y VPS; mayor valor implica mayor prioridad global."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado ISET/ISA calculado. Mayor valor implica mayor prioridad global."

        elif nombre_hoja == "Indicadores_Gestion":
            codigo = fila.get("Código", "")
            resultado = fila.get("Resultado principal", None)
            try:
                estandar, descripcion = interpretar_resultado_indicador(codigo, {"Resultado principal": resultado})
                df.at[idx, "Estándar_guía_SEEIC"] = estandar
                df.at[idx, "Descripción_resultado"] = descripcion
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Indicador calculado. Revisar el resultado frente al estándar definido en la guía SEEIC si aplica."

        elif nombre_hoja in ["Resultados_Prioridad", "Prioridad"]:
            try:
                df.at[idx, "Descripción_resultado"] = descripcion_prioridad(float(fila.get("Prioridad_estrategica", fila.get("Resultado", 0))))
                df.at[idx, "Estándar_guía_SEEIC"] = "Escala de prioridad del código: mayor valor implica mayor prioridad estratégica."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado de prioridad calculado. Mayor valor implica mayor prioridad."

        elif nombre_hoja in ["Resultados_Idoneidad", "Idoneidad"]:
            try:
                df.at[idx, "Descripción_resultado"] = descripcion_idoneidad(float(fila.get("Idoneidad", fila.get("Resultado", 0))))
                df.at[idx, "Estándar_guía_SEEIC"] = "Escala de idoneidad del código: mayor valor implica mayor adecuación para el propósito."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado de idoneidad calculado. Revisar si el equipo sigue siendo adecuado para su propósito."

        elif nombre_hoja in ["Resultados_Riesgo", "Riesgo"]:
            try:
                df.at[idx, "Descripción_resultado"] = descripcion_riesgo(float(fila.get("Riesgo", fila.get("Resultado", 0))))
                df.at[idx, "Estándar_guía_SEEIC"] = "Matriz de riesgo del código: mayor valor implica mayor nivel de riesgo."
            except Exception:
                df.at[idx, "Descripción_resultado"] = "Resultado de riesgo calculado. Mayor valor implica mayor riesgo."

        else:
            df.at[idx, "Descripción_resultado"] = "Resultado calculado por la aplicación."

    # Coloca las columnas explicativas al final para que sean fáciles de localizar.
    columnas_explicativas = ["Estándar_guía_SEEIC", "Descripción_resultado"]
    otras = [c for c in df.columns if c not in columnas_explicativas]
    return df[otras + columnas_explicativas]


def convertir_a_excel(df, nombre_hoja):
    df_exportar = asegurar_columnas_descripcion(df, nombre_hoja)
    salida = BytesIO()
    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        df_exportar.to_excel(writer, index=False, sheet_name=nombre_hoja)
    salida.seek(0)
    return salida

def _valor_para_informe(valor):
    """Convierte valores de pandas/numpy a texto legible para el informe Word."""
    try:
        if pd.isna(valor):
            return ""
    except Exception:
        pass

    if isinstance(valor, float):
        if valor.is_integer():
            return str(int(valor))
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    return str(valor)


def _titulo_informe(nombre_hoja):
    titulos = {
        "Resultados_CCV": "Informe SEEIC - Coste de ciclo de vida y vida útil",
        "Resultados_IRE": "Informe SEEIC - Financiación IRE",
        "Resultados_ISET_ISA": "Informe SEEIC - ISET / ISA",
        "Indicadores_Gestion": "Informe SEEIC - Indicadores de gestión",
        "Prioridad": "Informe SEEIC - Prioridad estratégica",
        "Resultados_Prioridad": "Informe SEEIC - Prioridad estratégica",
        "Idoneidad": "Informe SEEIC - Idoneidad para el propósito",
        "Resultados_Idoneidad": "Informe SEEIC - Idoneidad para el propósito",
        "Riesgo": "Informe SEEIC - Evaluación de riesgo",
        "Resultados_Riesgo": "Informe SEEIC - Evaluación de riesgo",
    }
    return titulos.get(nombre_hoja, f"Informe SEEIC - {nombre_hoja}")


def convertir_a_word(df, nombre_hoja):
    """
    Genera un informe Word con todos los registros de la tabla visible.

    Incluye todos los valores introducidos/calculados, el estándar SEEIC aplicado
    y la descripción del resultado. Se usa justo debajo del botón de Excel.
    """
    try:
        from docx import Document
        from docx.shared import Inches, Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except Exception as error:
        raise RuntimeError(
            "Para generar informes Word debes instalar python-docx: pip install python-docx"
        ) from error

    df_exportar = asegurar_columnas_descripcion(df, nombre_hoja)
    salida = BytesIO()
    documento = Document()

    # Márgenes moderados para que las tablas respiren.
    for section in documento.sections:
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)

    estilos = documento.styles
    estilos["Normal"].font.name = "Calibri"
    estilos["Normal"].font.size = Pt(10)

    # Logo si está disponible.
    posibles_logos = [
        Path(__file__).parent / "apple-touch-icon.png",
        Path(__file__).parent / "logo.png",
        Path("apple-touch-icon.png"),
        Path("logo.png"),
        Path("/mnt/data/apple-touch-icon.png"),
    ]
    for logo in posibles_logos:
        if logo.exists():
            parrafo_logo = documento.add_paragraph()
            parrafo_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_logo = parrafo_logo.add_run()
            run_logo.add_picture(str(logo), width=Inches(1.1))
            break

    titulo = documento.add_heading(_titulo_informe(nombre_hoja), level=0)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    fecha = pd.Timestamp.today().strftime("%d/%m/%Y")
    subtitulo = documento.add_paragraph(f"Fecha de generación: {fecha}")
    subtitulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    documento.add_paragraph(
        "Este informe se ha generado automáticamente a partir de los datos calculados en la herramienta SEEIC. "
        "Incluye los valores introducidos, los resultados obtenidos, el estándar aplicado cuando procede y la descripción interpretativa del resultado."
    )

    documento.add_heading("Resumen", level=1)
    documento.add_paragraph(f"Número de registros incluidos: {len(df_exportar)}")

    if "Descripción_resultado" in df_exportar.columns:
        documento.add_paragraph(
            "La interpretación incluida en cada ficha procede de la lógica SEEIC incorporada en la calculadora y de los estándares definidos para cada pestaña/indicador cuando están disponibles."
        )

    documento.add_heading("Resultados detallados", level=1)

    columnas_excluir = []
    for numero, (_, fila) in enumerate(df_exportar.iterrows(), start=1):
        if "Dispositivo" in df_exportar.columns and str(fila.get("Dispositivo", "")).strip():
            encabezado = f"{numero}. {fila.get('Dispositivo')}"
        elif "Código" in df_exportar.columns:
            encabezado = f"{numero}. {fila.get('Código', '')} - {fila.get('Indicador', '')}"
        elif "Indicador" in df_exportar.columns:
            encabezado = f"{numero}. {fila.get('Indicador', '')}"
        else:
            encabezado = f"{numero}. Registro evaluado"

        documento.add_heading(str(encabezado), level=2)

        # Bloque destacado de estándar y descripción, si existen.
        estandar = _valor_para_informe(fila.get("Estándar_guía_SEEIC", ""))
        descripcion = _valor_para_informe(fila.get("Descripción_resultado", ""))
        if estandar:
            p = documento.add_paragraph()
            p.add_run("Estándar SEEIC aplicado: ").bold = True
            p.add_run(estandar)
        if descripcion:
            p = documento.add_paragraph()
            p.add_run("Descripción del resultado: ").bold = True
            p.add_run(descripcion)

        tabla = documento.add_table(rows=1, cols=2)
        tabla.style = "Table Grid"
        cabecera = tabla.rows[0].cells
        cabecera[0].text = "Campo"
        cabecera[1].text = "Valor"

        for columna in df_exportar.columns:
            if columna in columnas_excluir:
                continue
            valor = _valor_para_informe(fila.get(columna, ""))
            fila_tabla = tabla.add_row().cells
            fila_tabla[0].text = str(columna)
            fila_tabla[1].text = valor

    documento.add_page_break()
    documento.add_heading("Tabla resumen", level=1)

    # Tabla resumen compacta con columnas clave.
    columnas_clave = []
    for col in [
        "Dispositivo", "Código", "Indicador", "Resultado principal", "IRE", "ISET",
        "Vida_util_efectiva", "Estado_SEEIC", "Prioridad", "Idoneidad", "Riesgo",
        "Estándar_guía_SEEIC", "Descripción_resultado"
    ]:
        if col in df_exportar.columns and col not in columnas_clave:
            columnas_clave.append(col)

    if not columnas_clave:
        columnas_clave = list(df_exportar.columns[: min(6, len(df_exportar.columns))])

    tabla_resumen = documento.add_table(rows=1, cols=len(columnas_clave))
    tabla_resumen.style = "Table Grid"
    for i, col in enumerate(columnas_clave):
        tabla_resumen.rows[0].cells[i].text = str(col)

    for _, fila in df_exportar.iterrows():
        celdas = tabla_resumen.add_row().cells
        for i, col in enumerate(columnas_clave):
            celdas[i].text = _valor_para_informe(fila.get(col, ""))

    documento.save(salida)
    salida.seek(0)
    return salida


def boton_descargar_word(df, nombre_hoja, file_name, key):
    """Muestra el botón de descarga Word justo debajo del Excel."""
    try:
        archivo_word = convertir_a_word(df, nombre_hoja)
        st.download_button(
            label="Descargar informe Word",
            data=archivo_word,
            file_name=file_name,
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key=key,
        )
    except Exception as error:
        st.warning(str(error))



# ============================================================
# 1. CCV + VIDA ÚTIL SEEIC
# ============================================================

ESCALA_IMPACTO = {
    "Muy favorable": 15,
    "Favorable": 10,
    "Ligeramente favorable": 5,
    "Normal": 0,
    "Ligeramente desfavorable": -5,
    "Desfavorable": -10,
    "Muy desfavorable": -20,
}

FACTORES_SEEIC = [
    "Uso",
    "Entorno_Fisico",
    "Mantenimiento",
    "Soporte_Fabricante",
    "Obsolescencia_Fisica",
    "Viabilidad_Financiera",
    "Legislacion",
    "Periodo_Uso",
    "Retiro",
    "Compatibilidad",
    "Obsolescencia_Tecnologica",
    "Estandares_Clinicos",
]

def aplicar_ipc(coste_anual, anos, ipc_porcentaje):
    ipc = ipc_porcentaje / 100
    if ipc == 0:
        return coste_anual * anos
    return coste_anual * (((1 + ipc) ** anos - 1) / ipc)

def calcular_vida_util(vut_inicial, factores):
    impacto_total = sum(ESCALA_IMPACTO.get(valor, 0) for valor in factores.values())
    vida_util_efectiva = vut_inicial * (1 + impacto_total / 100)

    if impacto_total < -20:
        estado = "ALERTA: Evaluación de riesgos para reemplazo"
    elif impacto_total > 0:
        estado = "EXTENDIDA: Mantenimiento optimizado"
    else:
        estado = "Normal"

    return impacto_total, vida_util_efectiva, estado


def describir_estado_ccv(estado, impacto_total):
    if impacto_total < -20:
        return "Impacto desfavorable: la vida útil efectiva se reduce y conviene valorar riesgo o reemplazo."
    if impacto_total > 0:
        return "Impacto favorable: la vida útil efectiva se amplía respecto a la VUT inicial."
    return "Situación normal: la vida útil efectiva se mantiene próxima a la VUT inicial."

def calcular_ccv(datos, factores):
    impacto_total, vida_util_efectiva, estado = calcular_vida_util(
        datos["VUT_Inicial"], factores
    )

    valor_adquisicion = datos["Valor_Adquisicion"]
    valor_sin_iva = datos["Valor_sin_IVA"]
    valor_prestamo_mensual = datos["Valor_Prestamo_Mensual"]
    meses_prestamo = datos["Meses_Prestamo"]

    if valor_adquisicion > 0:
        tipo_adquisicion = "Compra con IVA"
        coste_adquisicion_final = valor_adquisicion
        coste_prestamo_total = 0
        meses_prestamo_calculados = 0
        criterio_prestamo = "No aplica"
    elif valor_sin_iva > 0:
        tipo_adquisicion = "Compra sin IVA"
        coste_adquisicion_final = valor_sin_iva * 1.21
        coste_prestamo_total = 0
        meses_prestamo_calculados = 0
        criterio_prestamo = "No aplica"
    else:
        if valor_prestamo_mensual <= 0:
            raise ValueError(
                "Si no tienes valor de adquisición ni valor sin IVA, debes introducir el valor de préstamo mensual."
            )

        tipo_adquisicion = "Préstamo / alquiler"
        coste_adquisicion_final = 0

        if meses_prestamo > 0:
            coste_prestamo_total = valor_prestamo_mensual * meses_prestamo
            meses_prestamo_calculados = meses_prestamo
            criterio_prestamo = "Meses indicados por el usuario"
        else:
            meses_prestamo_calculados = datos["VUT_Inicial"] * 12
            coste_prestamo_total = valor_prestamo_mensual * meses_prestamo_calculados
            criterio_prestamo = "Indefinido: calculado durante toda la VUT inicial SEEIC"

    total_adquisicion = (
        coste_adquisicion_final
        + coste_prestamo_total
        + datos["Valor_Instalacion"]
        + datos["Coste_Formacion"]
        + datos["Valor_Garantia"]
    )

    coste_fungibles_anual = (
        datos["Numero_Fungibles"]
        * datos["Pacientes_Anuales"]
        * datos["Coste_Unitario_Fungible"]
    )

    coste_mantenimiento_correctivo_anual = (
        datos["Mantenimiento"]
        * 12
        * datos["Coste_Mantenimiento_Correctivo"]
    )

    horas_totales_anuales = 24 * 365
    horas_apagado_anual = max(
        horas_totales_anuales
        - datos["Horas_Encendido_Anual"]
        - datos["Horas_StandBy_Anual"],
        0,
    )

    coste_energia_encendido_anual = (
        datos["Potencia_Encendido_kW"]
        * datos["Horas_Encendido_Anual"]
        * datos["Precio_kWh"]
    )

    coste_energia_standby_anual = (
        datos["Potencia_StandBy_kW"]
        * datos["Horas_StandBy_Anual"]
        * datos["Precio_kWh"]
    )

    coste_energia_apagado_anual = (
        datos["Potencia_Apagado_kW"]
        * horas_apagado_anual
        * datos["Precio_kWh"]
    )

    coste_energia_total_anual = (
        coste_energia_encendido_anual
        + coste_energia_standby_anual
        + coste_energia_apagado_anual
    )

    total_eliminacion_neta = datos["Coste_Eliminacion"] - datos["Valor_Residual"]

    costes_operacion_anuales = (
        coste_fungibles_anual
        + coste_mantenimiento_correctivo_anual
        + coste_energia_total_anual
        + datos["Servicios_Externos_Anual"]
    )

    coste_fungibles_total_vida_util_ipc = aplicar_ipc(
        coste_fungibles_anual,
        vida_util_efectiva,
        datos["IPC_porcentaje"]
    )

    coste_mantenimiento_total_vida_util_ipc = aplicar_ipc(
        coste_mantenimiento_correctivo_anual,
        vida_util_efectiva,
        datos["IPC_porcentaje"]
    )

    coste_energia_total_vida_util_ipc = aplicar_ipc(
        coste_energia_total_anual,
        vida_util_efectiva,
        datos["IPC_porcentaje"]
    )

    servicios_externos_total_vida_util_ipc = aplicar_ipc(
        datos["Servicios_Externos_Anual"],
        vida_util_efectiva,
        datos["IPC_porcentaje"]
    )

    costes_operacion_total_vida_util_ipc = (
        coste_fungibles_total_vida_util_ipc
        + coste_mantenimiento_total_vida_util_ipc
        + coste_energia_total_vida_util_ipc
        + servicios_externos_total_vida_util_ipc
    )

    costes_operacion_total_vut_inicial_ipc = aplicar_ipc(
        costes_operacion_anuales,
        datos["VUT_Inicial"],
        datos["IPC_porcentaje"]
    )

    ccv_vut_inicial_con_ipc = (
        total_adquisicion
        + costes_operacion_total_vut_inicial_ipc
        + total_eliminacion_neta
    )

    ccv_vida_util_con_ipc = (
        total_adquisicion
        + costes_operacion_total_vida_util_ipc
        + total_eliminacion_neta
    )

    ccv_vut_inicial_sin_ipc = (
        total_adquisicion
        + costes_operacion_anuales * datos["VUT_Inicial"]
        + total_eliminacion_neta
    )

    ccv_vida_util_sin_ipc = (
        total_adquisicion
        + costes_operacion_anuales * vida_util_efectiva
        + total_eliminacion_neta
    )

    return {
        **datos,
        **factores,
        "Tipo_adquisicion": tipo_adquisicion,
        "Criterio_prestamo": criterio_prestamo,
        "Meses_prestamo_calculados": round(meses_prestamo_calculados, 2),
        "Coste_prestamo_total": round(coste_prestamo_total, 2),
        "Impacto_total_porcentaje": round(impacto_total, 2),
        "Vida_util_efectiva": round(vida_util_efectiva, 2),
        "Estado_SEEIC": estado,
        "Estándar_guía_SEEIC": CRITERIO_CCV_SEEIC,
        "Descripción_resultado": describir_estado_ccv(estado, impacto_total),
        "Coste_adquisicion_calculado": round(total_adquisicion, 2),
        "Coste_fungibles_anual": round(coste_fungibles_anual, 2),
        "Coste_mantenimiento_correctivo_anual": round(coste_mantenimiento_correctivo_anual, 2),
        "Horas_Apagado_Anual": round(horas_apagado_anual, 2),
        "Coste_energia_encendido_anual": round(coste_energia_encendido_anual, 2),
        "Coste_energia_standby_anual": round(coste_energia_standby_anual, 2),
        "Coste_energia_apagado_anual": round(coste_energia_apagado_anual, 2),
        "Coste_energia_total_anual": round(coste_energia_total_anual, 2),
        "Costes_operacion_anuales": round(costes_operacion_anuales, 2),
        "Total_eliminacion_neta": round(total_eliminacion_neta, 2),
        "Coste_fungibles_total_vida_util_con_IPC": round(coste_fungibles_total_vida_util_ipc, 2),
        "Coste_mantenimiento_total_vida_util_con_IPC": round(coste_mantenimiento_total_vida_util_ipc, 2),
        "Coste_energia_total_vida_util_con_IPC": round(coste_energia_total_vida_util_ipc, 2),
        "Servicios_externos_total_vida_util_con_IPC": round(servicios_externos_total_vida_util_ipc, 2),
        "Costes_operacion_total_vida_util_con_IPC": round(costes_operacion_total_vida_util_ipc, 2),
        "CCV_VUT_inicial_sin_IPC": round(ccv_vut_inicial_sin_ipc, 2),
        "CCV_vida_util_efectiva_sin_IPC": round(ccv_vida_util_sin_ipc, 2),
        "CCV_VUT_inicial_con_IPC": round(ccv_vut_inicial_con_ipc, 2),
        "CCV_vida_util_efectiva_con_IPC": round(ccv_vida_util_con_ipc, 2),
        "Coste_medio_anual_VUT_inicial_sin_IPC": round(ccv_vut_inicial_sin_ipc / datos["VUT_Inicial"], 2),
        "Coste_medio_anual_vida_util_efectiva_sin_IPC": round(ccv_vida_util_sin_ipc / vida_util_efectiva, 2),
        "Coste_medio_anual_VUT_inicial_con_IPC": round(ccv_vut_inicial_con_ipc / datos["VUT_Inicial"], 2),
        "Coste_medio_anual_vida_util_efectiva_con_IPC": round(ccv_vida_util_con_ipc / vida_util_efectiva, 2),
    }

def pagina_ccv():
    st.title("Calculadora de Coste de Ciclo de Vida y Vida Útil SEEIC")
    st.info(
        "Esta pestaña calcula el coste total de un equipo durante su vida útil y ajusta la vida útil "
        "según los factores SEEIC. Si un factor es más desfavorable, reduce la vida útil efectiva."
    )
    mostrar_escala("Cómo rellenar la escala SEEIC de vida útil", ESCALA_CCV_TEXTO)
    st.write("Introduce los datos del equipo, pulsa calcular y se irá añadiendo a la tabla.")

    with st.form("formulario_ccv"):
        st.subheader("Datos generales")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            dispositivo = seleccionar_dispositivo(key="ccv_dispositivo")
        with col2:
            vut_inicial = st.number_input(
                "VUT inicial SEEIC (años)",
                min_value=0.1,
                value=10.0,
                step=0.5,
                help="Vida útil teórica inicial del equipo antes de corregirla con los factores SEEIC.",
                key="ccv_vut",
            format="%g"
)
            ipc = st.number_input(
                "IPC anual (%)",
                min_value=0.0,
                max_value=5.0,
                value=0.0,
                step=0.1,
                help="Incremento anual de precios aplicado a los costes recurrentes.",
                key="ccv_ipc",
            format="%g"
)

        with col3:
            valor_adquisicion = st.number_input(
                "Valor adquisición con IVA (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Si lo rellenas, el programa tomará este valor como compra principal.",
                key="ccv_va",
            format="%g"
)
            valor_sin_iva = st.number_input(
                "Valor sin IVA (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Si no rellenas el valor con IVA, puedes introducir aquí el importe sin IVA.",
                key="ccv_vsi",
            format="%g"
)

        with col4:
            valor_instalacion = st.number_input(
                "Valor instalación (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Coste de instalación y puesta en marcha.",
                key="ccv_vi",
            format="%g"
)
            coste_formacion = st.number_input(
                "Coste formación (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Coste de formación para el personal que usará el equipo.",
                key="ccv_cf",
            format="%g"
)
            valor_garantia = st.number_input(
                "Valor garantía (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Importe asociado a garantía o extensión de garantía.",
                key="ccv_vg",
            format="%g"
)

        st.subheader("Préstamo / alquiler")
        tipo_prestamo = st.selectbox(
            "¿El dispositivo es de préstamo/alquiler?",
            ["No", "Sí, con meses definidos", "Sí, indefinido"],
            help="Indica si el equipo no se compra sino que se alquila o cede.",
            key="ccv_tipo_prestamo"
        )

        col1, col2 = st.columns(2)

        with col1:
            valor_prestamo_mensual = st.number_input(
                "Valor préstamo mensual (€ / mes)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Importe mensual del alquiler o préstamo.",
                key="ccv_prestamo_mensual",
            format="%g"
)

        with col2:
            if tipo_prestamo == "Sí, con meses definidos":
                meses_prestamo = st.number_input(
                    "Meses de préstamo",
                    min_value=1.0,
                    value=12.0,
                    step=1.0,
                    help="Duración del préstamo en meses.",
                    key="ccv_meses_prestamo",
                format="%g"
)
            else:
                meses_prestamo = 0.0

        st.caption(
            "Si no introduces valor de adquisición ni valor sin IVA, el programa usará el préstamo. "
            "Si el préstamo es indefinido, se calcula durante toda la VUT inicial SEEIC."
        )

        st.subheader("Fungibles, mantenimiento y energía")
        col1, col2, col3 = st.columns(3)

        with col1:
            numero_fungibles = st.number_input(
                "Nº fungibles por paciente",
                min_value=0.0,
                value=0.0,
                step=1.0,
                help="Número de fungibles consumidos por cada paciente.",
                key="ccv_nf",
            format="%g"
)
            pacientes_anuales = st.number_input(
                "Pacientes anuales",
                min_value=0.0,
                value=0.0,
                step=1.0,
                help="Número de pacientes atendidos en un año.",
                key="ccv_pa",
            format="%g"
)
            coste_unitario_fungible = st.number_input(
                "Coste unitario fungible (€)",
                min_value=0.0,
                value=0.0,
                step=0.1,
                help="Precio de cada fungible.",
                key="ccv_cuf",
            format="%g"
)

        with col2:
            mantenimiento = st.number_input(
                "Mantenimiento correctivo: veces/mes",
                min_value=0.0,
                value=0.0,
                step=1.0,
                help="Número medio de intervenciones correctivas al mes.",
                key="ccv_mant",
            format="%g"
)
            coste_mantenimiento_correctivo = st.number_input(
                "Coste mantenimiento correctivo unitario (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Coste de una intervención correctiva.",
                key="ccv_cmc",
            format="%g"
)
            servicios_externos_anual = st.number_input(
                "Servicios externos anuales (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Costes anuales de servicios externos contratados.",
                key="ccv_sea",
            format="%g"
)

        with col3:
            horas_encendido_anual = st.number_input(
                "Horas encendido/año",
                min_value=0.0,
                value=2000.0,
                step=100.0,
                help="Horas en las que el equipo está funcionando.",
                key="ccv_hea",
            format="%g"
)
            horas_standby_anual = st.number_input(
                "Horas stand-by/año",
                min_value=0.0,
                value=1000.0,
                step=100.0,
                help="Horas en espera o bajo consumo.",
                key="ccv_hsa",
            format="%g"
)
            precio_kwh = st.number_input(
                "Precio kWh (€)",
                min_value=0.0,
                value=0.20,
                step=0.01,
                help="Precio aplicado al consumo energético.",
                key="ccv_pkwh",
            format="%g"
)

        col1, col2, col3 = st.columns(3)

        with col1:
            potencia_encendido_kw = st.number_input(
                "Potencia encendido (kW)",
                min_value=0.0,
                value=0.5,
                step=0.1,
                help="Consumo eléctrico del equipo cuando está activo.",
                key="ccv_pek",
            format="%g"
)

        with col2:
            potencia_standby_kw = st.number_input(
                "Potencia stand-by (kW)",
                min_value=0.0,
                value=0.05,
                step=0.01,
                help="Consumo eléctrico en modo espera.",
                key="ccv_psk",
            format="%g"
)

        with col3:
            potencia_apagado_kw = st.number_input(
                "Potencia apagado (kW)",
                min_value=0.0,
                value=0.0,
                step=0.01,
                help="Consumo eléctrico cuando el equipo está apagado.",
                key="ccv_pak",
            format="%g"
)

        st.subheader("Eliminación")
        col1, col2 = st.columns(2)

        with col1:
            coste_eliminacion = st.number_input(
                "Coste eliminación (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Coste de retirada o eliminación del equipo.",
                key="ccv_ce",
            format="%g"
)
        with col2:
            valor_residual = st.number_input(
                "Valor residual (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Valor que puede recuperarse al final de la vida útil.",
                key="ccv_vr",
            format="%g"
)

        st.subheader("Evaluación SEEIC")
        st.caption(
            "Cada factor se puntúa con una escala cualitativa. Normalmente, cuanto más desfavorable sea "
            "la situación de ese factor, más reduce la vida útil efectiva."
        )

        factores = {}
        opciones = list(ESCALA_IMPACTO.keys())
        cols = st.columns(3)

        for i, factor in enumerate(FACTORES_SEEIC):
            with cols[i % 3]:
                factores[factor] = st.selectbox(
                    factor.replace("_", " "),
                    opciones,
                    index=3,
                    help=f"Valora el factor {factor.replace('_', ' ').lower()} en la escala SEEIC.",
                    key=f"ccv_factor_{factor}"
                )

        calcular = st.form_submit_button("Calcular y añadir equipo")

        if calcular:
            datos = {
                "Dispositivo": dispositivo,
                "VUT_Inicial": vut_inicial,
                "IPC_porcentaje": ipc,
                "Valor_Adquisicion": valor_adquisicion,
                "Valor_sin_IVA": valor_sin_iva,
                "Tipo_prestamo_seleccionado": tipo_prestamo,
                "Valor_Prestamo_Mensual": valor_prestamo_mensual,
                "Meses_Prestamo": meses_prestamo,
                "Valor_Instalacion": valor_instalacion,
                "Coste_Formacion": coste_formacion,
                "Valor_Garantia": valor_garantia,
                "Numero_Fungibles": numero_fungibles,
                "Pacientes_Anuales": pacientes_anuales,
                "Coste_Unitario_Fungible": coste_unitario_fungible,
                "Mantenimiento": mantenimiento,
                "Coste_Mantenimiento_Correctivo": coste_mantenimiento_correctivo,
                "Horas_Encendido_Anual": horas_encendido_anual,
                "Horas_StandBy_Anual": horas_standby_anual,
                "Potencia_Encendido_kW": potencia_encendido_kw,
                "Potencia_StandBy_kW": potencia_standby_kw,
                "Potencia_Apagado_kW": potencia_apagado_kw,
                "Precio_kWh": precio_kwh,
                "Servicios_Externos_Anual": servicios_externos_anual,
                "Coste_Eliminacion": coste_eliminacion,
                "Valor_Residual": valor_residual,
            }

            try:
                resultado = calcular_ccv(datos, factores)
                st.session_state.tabla_ccv.append(resultado)
                st.success("Equipo añadido correctamente")
            except Exception as error:
                st.error(str(error))

    if len(st.session_state.tabla_ccv) > 0:
        st.subheader("Tabla acumulada de equipos")
        df_resultados = pd.DataFrame(st.session_state.tabla_ccv)
        st.dataframe(df_resultados)
        archivo_excel = convertir_a_excel(df_resultados, "Resultados_CCV")
        st.download_button(
            label="Descargar Excel con todos los equipos",
            data=archivo_excel,
            file_name="resultado_ccv_vida_util_con_IPC_y_prestamo.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="descargar_ccv"
        )
        boton_descargar_word(
            df_resultados,
            "Resultados_CCV",
            "informe_CCV_vida_util_SEEIC.docx",
            "descargar_word_ccv"
        )

        if st.button("Borrar tabla", key="borrar_ccv"):
            st.session_state.tabla_ccv = []
            rerun_app()
    else:
        st.info("Todavía no has añadido ningún equipo.")

# ============================================================
# 2. IRE FINANCIACIÓN
# ============================================================

def describir_ire(valor):
    if valor >= 8:
        return "Resultado alto en la escala IRE: prioridad muy alta de financiación o sustitución dentro de la comparación."
    if valor >= 6:
        return "Resultado alto-medio en la escala IRE: revisar frente al resto de equipos y valorar financiación."
    if valor >= 4:
        return "Resultado medio en la escala IRE: prioridad moderada; conviene seguimiento y comparación con otros activos."
    return "Resultado bajo en la escala IRE con los datos introducidos: menor prioridad relativa."

# ============================================================
# 2. IRE FINANCIACIÓN
# ============================================================

def calcular_ire(datos):
    if datos["Coste_previsto_equipo_nuevo"] == 0:
        raise ValueError("El coste previsto del equipo nuevo no puede ser 0.")

    if datos["Coste_compra_equipo_sustituido"] == 0:
        raise ValueError("El coste de compra del equipo sustituido no puede ser 0.")

    cM = (datos["Coste_mantenimiento_ultimo_anio"] / datos["Coste_previsto_equipo_nuevo"]) * 4
    cM = min(cM, 4)

    dcM = (
        datos["Disminucion_costes_personal_fungible"]
        / (0.10 * datos["Coste_compra_equipo_sustituido"])
    ) * 2
    dcM = min(dcM, 2)

    ire = (
        datos["E"] * 0.52
        + datos["P"] * 0.12
        + datos["I"] * 0.06
        + datos["C"] * 0.08
        + datos["D"] * 0.10
        + (datos["Hd"] + datos["DF"] + datos["NU"]) * 0.10
        + (cM + dcM) * 0.02
    )

    return {
        **datos,
        "cM_calculado": round(cM, 2),
        "dcM_calculado": round(dcM, 2),
        "IRE": round(ire, 2),
        "Estándar_guía_SEEIC": CRITERIO_IRE_SEEIC,
        "Descripción_resultado": describir_ire(ire),
    }

def preparar_tabla_ire():
    if len(st.session_state.tabla_ire) == 0:
        return pd.DataFrame()

    df = pd.DataFrame(list(st.session_state.tabla_ire))
    df = df.sort_values(by="IRE", ascending=False).reset_index(drop=True)
    df["Prioridad_relativa"] = range(1, len(df) + 1)
    df["Interpretacion"] = df["Prioridad_relativa"].apply(
        lambda x: "Mayor prioridad de financiación" if x == 1 else "Menor prioridad relativa"
    )
    return df

def pagina_ire():
    st.title("Fórmula de puntuación para decidir financiación de equipamiento médico")
    st.info(
        "Esta pestaña calcula una puntuación de prioridad para decidir qué equipos financiar antes. "
        "Cuanto mayor es la puntuación, mayor es la necesidad de renovación o sustitución."
    )
    mostrar_escala("Cómo rellenar las escalas IRE", ESCALA_IRE_TEXTO)
    st.write("Introduce los datos de cada equipo. Al calcular, se añadirá a la tabla y se ordenará por prioridad.")

    with st.form("formulario_ire"):
        st.subheader("Datos del dispositivo")
        dispositivo = seleccionar_dispositivo(key="ire_dispositivo")

        st.subheader("Puntuaciones principales")
        st.info(
            "E = Estado del equipo. P = Prioridad asistencial. I = Impacto clínico. C = Criticidad del equipo. "
            "D = Disponibilidad tecnológica. Hd = Horas de disponibilidad. DF = Dificultad de financiación. "
            "NU = Necesidad de uso."
        )

        # La escala IRE ya se muestra arriba para evitar repetir etiquetas.

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            E = st.number_input(
                "E - Estado del equipo",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Valora el estado general del equipo: conservación, desgaste y funcionamiento.",
                key="ire_E",
            format="%g"
)
            P = st.number_input(
                "P - Prioridad asistencial",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Importancia del equipo para la actividad asistencial.",
                key="ire_P",
            format="%g"
)

        with col2:
            I = st.number_input(
                "I - Impacto clínico",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Impacto clínico si el equipo falla o no está disponible.",
                key="ire_I",
            format="%g"
)
            C = st.number_input(
                "C - Criticidad del equipo",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Criticidad dentro del servicio o del proceso clínico.",
                key="ire_C",
            format="%g"
)

        with col3:
            D = st.number_input(
                "D - Disponibilidad tecnológica",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Facilidad de encontrar tecnología equivalente en el mercado.",
                key="ire_D",
            format="%g"
)
            Hd = st.number_input(
                "Hd - Horas de disponibilidad",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Necesidad de disponibilidad del equipo en el tiempo.",
                key="ire_Hd",
            format="%g"
)

        with col4:
            DF = st.number_input(
                "DF - Dificultad de financiación",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Dificultad para obtener financiación del equipo.",
                key="ire_DF",
            format="%g"
)
            NU = st.number_input(
                "NU - Necesidad de uso",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Necesidad real de uso del equipo en la práctica diaria.",
                key="ire_NU",
            format="%g"
)

        st.subheader("Datos económicos")
        col5, col6 = st.columns(2)

        with col5:
            coste_mantenimiento_ultimo_anio = st.number_input(
                "Coste mantenimiento último año (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Coste de mantenimiento del último año.",
                key="ire_cmant",
            format="%g"
)
            coste_previsto_equipo_nuevo = st.number_input(
                "Coste previsto equipo nuevo (€)",
                min_value=0.0,
                value=10000.0,
                step=100.0,
                help="Coste estimado de un equipo nuevo similar.",
                key="ire_cprev",
            format="%g"
)

        with col6:
            disminucion_costes_personal_fungible = st.number_input(
                "Disminución costes personal/fungible (€)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                help="Ahorro estimado al sustituir o renovar el equipo.",
                key="ire_disminucion",
            format="%g"
)
            coste_compra_equipo_sustituido = st.number_input(
                "Coste compra equipo sustituido (€)",
                min_value=0.0,
                value=10000.0,
                step=100.0,
                help="Coste de compra del equipo que sería reemplazado.",
                key="ire_csust",
            format="%g"
)

        calcular = st.form_submit_button("Calcular y añadir equipo")

        if calcular:
            datos = {
                "Dispositivo": dispositivo,
                "E": E,
                "P": P,
                "I": I,
                "C": C,
                "D": D,
                "Hd": Hd,
                "DF": DF,
                "NU": NU,
                "Coste_mantenimiento_ultimo_anio": coste_mantenimiento_ultimo_anio,
                "Coste_previsto_equipo_nuevo": coste_previsto_equipo_nuevo,
                "Disminucion_costes_personal_fungible": disminucion_costes_personal_fungible,
                "Coste_compra_equipo_sustituido": coste_compra_equipo_sustituido,
            }

            try:
                resultado = calcular_ire(datos)
                st.session_state.tabla_ire.append(resultado)
                st.success("Equipo añadido correctamente")
            except Exception as error:
                st.error(str(error))

    df_resultados = preparar_tabla_ire()

    if len(df_resultados) > 0:
        st.subheader("Tabla acumulada de equipos")
        st.dataframe(df_resultados)
        archivo_excel = convertir_a_excel(df_resultados, "Resultados_IRE")
        st.download_button(
            label="Descargar Excel con resultados IRE",
            data=archivo_excel,
            file_name="resultado_IRE_financiacion_equipamiento.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="descargar_ire"
        )
        boton_descargar_word(
            df_resultados,
            "Resultados_IRE",
            "informe_IRE_financiacion_SEEIC.docx",
            "descargar_word_ire"
        )

        if st.button("Borrar tabla", key="borrar_ire"):
            st.session_state.tabla_ire = []
            rerun_app()
    else:
        st.info("Todavía no has añadido ningún equipo.")

# ============================================================
# 3. ISET / ISA
# ============================================================

def describir_iset(valor):
    if valor >= 60:
        return "ISET elevado: la suma VSTE + ISA + VPS sitúa el equipo con prioridad muy alta dentro del modelo."
    if valor >= 35:
        return "ISET intermedio-alto: prioridad media-alta; comparar con el resto de equipos del listado."
    return "ISET bajo o moderado: menor prioridad relativa según los valores introducidos."

# ============================================================
# 3. ISET / ISA
# ============================================================

def calcular_iset_isa(datos):
    VSTE = (
        datos["coste_adquisicion"]
        + datos["coste_mantenimiento"]
        + datos["vida_util"]
        + datos["obsolescencia_tecnica"]
    )

    ISA = (
        datos["criticidad_clinica"]
        + datos["impacto_asistencial"]
        + datos["seguridad_paciente"]
        + datos["innovacion_clinica"]
    )

    VPS = (
        datos["equidad"]
        + datos["sostenibilidad"]
        + datos["impacto_social"]
    )

    ISET = VSTE + ISA + VPS

    return {
        **datos,
        "VSTE": round(VSTE, 2),
        "ISA": round(ISA, 2),
        "VPS": round(VPS, 2),
        "ISET": round(ISET, 2),
        "Estándar_guía_SEEIC": CRITERIO_ISET_SEEIC,
        "Descripción_resultado": describir_iset(ISET),
    }

def preparar_tabla_iset():
    if len(st.session_state.tabla_iset) == 0:
        return pd.DataFrame()

    df = pd.DataFrame(list(st.session_state.tabla_iset))
    df = df.sort_values(by="ISET", ascending=False).reset_index(drop=True)
    df["Prioridad_relativa"] = range(1, len(df) + 1)
    df["Interpretacion"] = df["Prioridad_relativa"].apply(
        lambda x: "Mayor prioridad" if x == 1 else "Menor prioridad relativa"
    )
    return df

def pagina_iset():
    st.title("Implementación del ISET y del ISA")
    st.info(
        "Esta pestaña combina tres bloques: VSTE (técnico-económico), ISA (asistencial) "
        "y VPS (político-social). Cuanto mayor sea el valor final, mayor será la prioridad del equipo."
    )
    mostrar_escala("Cómo rellenar las escalas ISET / ISA", ESCALA_ISET_TEXTO)
    st.write("Introduce los datos del equipo. Al calcular, se añadirá a la tabla acumulada y se generará un Excel.")

    with st.form("formulario_iset"):
        st.subheader("Datos del dispositivo")
        dispositivo = seleccionar_dispositivo(key="iset_dispositivo")

        st.subheader("Variables técnico-económicas")
        st.info(
            "VSTE = Valor Sintético Técnico-Económico. "
            "Resume el peso técnico y económico del equipo."
        )

        col1, col2 = st.columns(2)

        with col1:
            coste_adquisicion = st.number_input(
                "Coste adquisición",
                min_value=0.0,
                value=10000.0,
                step=100.0,
                help="Coste inicial de compra del equipo.",
                key="iset_ca",
            format="%g"
)
            coste_mantenimiento = st.number_input(
                "Coste mantenimiento",
                min_value=0.0,
                value=500.0,
                step=100.0,
                help="Coste anual o estimado de mantenimiento.",
                key="iset_cm",
            format="%g"
)

        with col2:
            vida_util = st.number_input(
                "Vida útil",
                min_value=0.0,
                value=10.0,
                step=0.5,
                help="Vida útil esperada del equipo.",
                key="iset_vu",
            format="%g"
)
            obsolescencia_tecnica = st.number_input(
                "Obsolescencia técnica",
                min_value=0.0,
                max_value=10.0,
                value=2.0,
                step=1.0,
                help="Grado de obsolescencia técnica del equipo.",
                key="iset_ot",
            format="%g"
)

        st.subheader("Variables asistenciales")
        st.info(
            "ISA = Índice Sintético Asistencial. "
            "Valora el impacto clínico y operativo del equipo."
        )
        # La escala ISET / ISA ya se muestra arriba para evitar repetir etiquetas.

        col3, col4 = st.columns(2)

        with col3:
            criticidad_clinica = st.number_input(
                "Criticidad clínica",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Importancia clínica del equipo dentro del proceso asistencial.",
                key="iset_cc",
            format="%g"
)
            impacto_asistencial = st.number_input(
                "Impacto asistencial",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Impacto que tendría su fallo o indisponibilidad en la asistencia.",
                key="iset_ia",
            format="%g"
)

        with col4:
            seguridad_paciente = st.number_input(
                "Seguridad del paciente",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Riesgo o beneficio sobre la seguridad del paciente.",
                key="iset_sp",
            format="%g"
)
            innovacion_clinica = st.number_input(
                "Innovación clínica",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Capacidad del equipo para aportar innovación o mejora clínica.",
                key="iset_ic",
            format="%g"
)

        st.subheader("Variables político-sociales")
        st.info(
            "VPS = Valor Político-Social. "
            "Representa factores de equidad, sostenibilidad e impacto social."
        )

        col5, col6, col7 = st.columns(3)

        with col5:
            equidad = st.number_input(
                "Equidad",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Valoración del impacto en equidad de acceso.",
                key="iset_equidad",
            format="%g"
)

        with col6:
            sostenibilidad = st.number_input(
                "Sostenibilidad",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Impacto en sostenibilidad ambiental o de recursos.",
                key="iset_sost",
            format="%g"
)

        with col7:
            impacto_social = st.number_input(
                "Impacto social",
                min_value=0.0,
                max_value=10.0,
                value=5.0,
                step=1.0,
                help="Relevancia social del equipo dentro del entorno asistencial.",
                key="iset_is",
            format="%g"
)

        calcular = st.form_submit_button("Calcular y añadir equipo")

        if calcular:
            datos = {
                "Dispositivo": dispositivo,
                "coste_adquisicion": coste_adquisicion,
                "coste_mantenimiento": coste_mantenimiento,
                "vida_util": vida_util,
                "obsolescencia_tecnica": obsolescencia_tecnica,
                "criticidad_clinica": criticidad_clinica,
                "impacto_asistencial": impacto_asistencial,
                "seguridad_paciente": seguridad_paciente,
                "innovacion_clinica": innovacion_clinica,
                "equidad": equidad,
                "sostenibilidad": sostenibilidad,
                "impacto_social": impacto_social,
            }

            try:
                resultado = calcular_iset_isa(datos)
                st.session_state.tabla_iset.append(resultado)
                st.success("Equipo añadido correctamente")
            except Exception as error:
                st.error(str(error))

    df_resultados = preparar_tabla_iset()

    if len(df_resultados) > 0:
        st.subheader("Tabla acumulada de equipos")
        st.dataframe(df_resultados)
        archivo_excel = convertir_a_excel(df_resultados, "Resultados_ISET_ISA")
        st.download_button(
            label="Descargar Excel con resultados ISET / ISA",
            data=archivo_excel,
            file_name="resultado_ISET_ISA_equipamiento.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="descargar_iset"
        )
        boton_descargar_word(
            df_resultados,
            "Resultados_ISET_ISA",
            "informe_ISET_ISA_SEEIC.docx",
            "descargar_word_iset"
        )

        if st.button("Borrar tabla", key="borrar_iset"):
            st.session_state.tabla_iset = []
            rerun_app()
    else:
        st.info("Todavía no has añadido ningún equipo.")
# ============================================================
# 4. GUÍA DE INDICADORES DE GESTIÓN SEEIC
# ============================================================

def dividir_seguro(numerador, denominador):
    if denominador == 0:
        raise ValueError("El denominador no puede ser 0 para calcular este indicador.")
    return numerador / denominador

INDICADORES_GESTION = {

    "A-I01": {
        "categoria": "Inventario",
        "nombre": "Total de PSANI inventariados",
        "formula": "Conteo de PSANI inventariados",
        "unidad": "PSANI",
        "inputs": [("psani_inventariados", "Total de PSANI inventariados", "n")],
        "calc": lambda v: v["psani_inventariados"],
    },
    "A-I02": {
        "categoria": "Inventario",
        "nombre": "Tasa de localización de equipos/dispositivos por Unidad asistencial",
        "formula": "Equipos inventariados y localizados en la unidad / Equipos inventariados asignados a la unidad × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_localizados_unidad", "Equipos/dispositivos inventariados y localizados en la Unidad Asistencial", "n"),
            ("equipos_asignados_unidad", "Equipos/dispositivos inventariados asignados a la Unidad Asistencial", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_localizados_unidad"], v["equipos_asignados_unidad"]) * 100,
    },
    "A-I03": {
        "categoria": "Inventario",
        "nombre": "Total de PSANI incluidos en el PIMP",
        "formula": "Recuento de equipos registrados en el PIMP",
        "unidad": "PSANI",
        "inputs": [("psani_pimp", "Total de PSANI incluidos en el Plan de Inspección y Mantenimiento Preventivo", "n")],
        "calc": lambda v: v["psani_pimp"],
    },
    "A-I04": {
        "categoria": "Inventario",
        "nombre": "Tasa de PSANI incluidos en el PIMP",
        "formula": "PSANI incluidos en el PIMP / PSANI inventariados × 100",
        "unidad": "%",
        "inputs": [
            ("psani_pimp", "Total de PSANI incluidos en el PIMP", "n"),
            ("psani_inventariados", "Total de PSANI inventariados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["psani_pimp"], v["psani_inventariados"]) * 100,
    },
    "A-I05": {
        "categoria": "Inventario",
        "nombre": "Tasa de PSANI con análisis de riesgo",
        "formula": "PSANI con análisis de riesgo / PSANI incluidos en el PIMP × 100",
        "unidad": "%",
        "inputs": [
            ("psani_analisis_riesgo", "Total de PSANI con análisis de riesgo documentado", "n"),
            ("psani_pimp", "Total de PSANI incluidos en el PIMP", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["psani_analisis_riesgo"], v["psani_pimp"]) * 100,
    },
    "A-I06": {
        "categoria": "Inventario",
        "nombre": "Total de altas de equipos/dispositivos realizadas en el periodo de análisis",
        "formula": "Recuento de equipos/dispositivos dados de alta en el periodo de análisis",
        "unidad": "altas",
        "inputs": [("altas_equipos", "Total de altas de equipos/dispositivos realizadas en el periodo", "n")],
        "calc": lambda v: v["altas_equipos"],
    },
    "A-I07": {
        "categoria": "Inventario",
        "nombre": "Tasa de verificación al alta de un PSANI",
        "formula": "Equipos con lista de verificación al alta / Altas de equipos/dispositivos realizadas × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_verificacion_alta", "Equipos con lista de verificación al alta", "n"),
            ("altas_equipos", "Total de altas de equipos/dispositivos realizadas", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_verificacion_alta"], v["altas_equipos"]) * 100,
    },
    "A-I08": {
        "categoria": "Inventario",
        "nombre": "Total de bajas de equipos/dispositivos realizadas en el periodo de análisis",
        "formula": "Recuento de equipos/dispositivos dados de baja en el periodo de análisis",
        "unidad": "bajas",
        "inputs": [("bajas_equipos", "Total de bajas de equipos/dispositivos realizadas en el periodo", "n")],
        "calc": lambda v: v["bajas_equipos"],
    },
    "A-I09": {
        "categoria": "Inventario",
        "nombre": "Total de reubicaciones de equipos/dispositivos realizadas en el periodo de análisis",
        "formula": "Recuento de equipos/dispositivos reubicados en el periodo de análisis",
        "unidad": "reubicaciones",
        "inputs": [("reubicaciones_equipos", "Total de reubicaciones de equipos/dispositivos realizadas en el periodo", "n")],
        "calc": lambda v: v["reubicaciones_equipos"],
    },
    "A-I10": {
        "categoria": "Inventario",
        "nombre": "Dispositivos con localización online sobre el total de inventario",
        "formula": "Dispositivos con localización online activa / Dispositivos inventariados × 100",
        "unidad": "%",
        "inputs": [
            ("dispositivos_localizacion_online", "Total de dispositivos con localización online activa", "n"),
            ("dispositivos_inventariados", "Total de dispositivos inventariados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["dispositivos_localizacion_online"], v["dispositivos_inventariados"]) * 100,
    },
    "A-I11": {
        "categoria": "Inventario",
        "nombre": "Equipos conectados a la red o a un sistema de información departamental",
        "formula": "Equipos conectados a red o sistema departamental / Equipos inventariados × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_conectados_red_departamental", "Total de equipos conectados a la red o a un sistema departamental", "n"),
            ("equipos_inventariados", "Total de equipos inventariados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_conectados_red_departamental"], v["equipos_inventariados"]) * 100,
    },
    "A-I12": {
        "categoria": "Inventario",
        "nombre": "Dispositivos monitorizados online sobre el total del inventario",
        "formula": "Equipos monitorizados online / Equipos inventariados × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_monitorizados_online", "Total de equipos monitorizados online", "n"),
            ("equipos_inventariados", "Total de equipos inventariados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_monitorizados_online"], v["equipos_inventariados"]) * 100,
    },
    "A-I13": {
        "categoria": "Inventario",
        "nombre": "Dispositivos conectados a la red con protección de ciberseguridad",
        "formula": "Equipos conectados con medidas activas de ciberseguridad / Equipos conectados a la red × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_ciberseguridad_activa", "Total de equipos con medidas activas de ciberseguridad", "n"),
            ("equipos_conectados_red", "Total de equipos conectados a la red", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_ciberseguridad_activa"], v["equipos_conectados_red"]) * 100,
    },
    "B-I01": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Total de intervenciones de mantenimiento preventivo planificadas",
        "formula": "Recuento de OT de mantenimiento preventivo abiertas en el periodo",
        "unidad": "OT",
        "inputs": [("ot_mp_abiertas", "OT de mantenimiento preventivo abiertas en el periodo", "n")],
        "calc": lambda v: v["ot_mp_abiertas"],
    },
    "B-I02": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Total de intervenciones de mantenimiento preventivo realizadas",
        "formula": "Recuento de OT de mantenimiento preventivo cerradas en el periodo",
        "unidad": "OT",
        "inputs": [("ot_mp_cerradas", "OT de mantenimiento preventivo cerradas en el periodo", "n")],
        "calc": lambda v: v["ot_mp_cerradas"],
    },
    "B-I03": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Tasa de cumplimiento del mantenimiento preventivo",
        "formula": "MP realizados / MP planificados × 100",
        "unidad": "%",
        "inputs": [
            ("mp_realizados", "Mantenimientos preventivos realizados", "n"),
            ("mp_planificados", "Mantenimientos preventivos planificados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["mp_realizados"], v["mp_planificados"]) * 100,
    },
    "B-I04": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "MP no realizados por no disponibilidad del PSANI",
        "formula": "MP no realizados por equipo en uso / MP planificados × 100",
        "unidad": "%",
        "inputs": [
            ("mp_no_realizados_uso", "MP no realizados por estar el equipo en uso", "n"),
            ("mp_planificados", "Mantenimientos preventivos planificados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["mp_no_realizados_uso"], v["mp_planificados"]) * 100,
    },
    "B-I05": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Tasa de cumplimiento del MP interno por técnico",
        "formula": "MP realizados por técnico interno / MP planificados a ese técnico × 100",
        "unidad": "%",
        "inputs": [
            ("mp_realizados_tecnico", "MP realizados por el técnico interno", "n"),
            ("mp_planificados_tecnico", "MP internos planificados a ese técnico", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["mp_realizados_tecnico"], v["mp_planificados_tecnico"]) * 100,
    },
    "B-I06": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Tasa de cumplimiento del MP externo por STA",
        "formula": "MP realizados por STA / MP asignados al técnico o empresa × 100",
        "unidad": "%",
        "inputs": [
            ("mp_realizados_sta", "MP realizados por STA", "n"),
            ("mp_asignados_empresa", "MP asignados al técnico/empresa", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["mp_realizados_sta"], v["mp_asignados_empresa"]) * 100,
    },
    "B-I07": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Relación horas de MP interno y horas laborales",
        "formula": "Horas de MP / Horas laborales totales × 100",
        "unidad": "%",
        "inputs": [
            ("horas_mp", "Total horas dedicadas al mantenimiento preventivo", "h"),
            ("horas_laborales", "Total horas laborales", "h"),
        ],
        "calc": lambda v: dividir_seguro(v["horas_mp"], v["horas_laborales"]) * 100,
    },
    "B-I08": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Total de días de parada por MP en PSANI con agendas programadas",
        "formula": "Σ días de inactividad por MP en equipos con agenda programada",
        "unidad": "días",
        "inputs": [("dias_parada_mp", "Suma de días de inactividad por MP", "d")],
        "calc": lambda v: v["dias_parada_mp"],
    },
    "B-I09": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Tasa de detección de fallos durante la IMP",
        "formula": "Fallos detectados durante la IMP / Equipos sometidos a IMP × 100",
        "unidad": "%",
        "inputs": [
            ("fallos_imp", "Nº de fallos detectados durante la IMP", "n"),
            ("equipos_imp", "Total de equipos sometidos a IMP", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["fallos_imp"], v["equipos_imp"]) * 100,
    },
    "B-I10": {
        "categoria": "Mantenimiento preventivo",
        "nombre": "Total de días de parada por IMP en PSANI de Servicios Centrales",
        "formula": "Σ días de inactividad por IMP en equipos de Servicios Centrales",
        "unidad": "días",
        "inputs": [("dias_parada_imp_sc", "Suma de días de inactividad por IMP en Servicios Centrales", "d")],
        "calc": lambda v: v["dias_parada_imp_sc"],
    },

    "C-I01": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Total de intervenciones de mantenimiento correctivo realizadas",
        "formula": "Conteo de OT de mantenimiento correctivo cerradas y desglose SEEIC por realizador y motivo",
        "unidad": "OT / %",
        "inputs": [
            ("ot_mc_cerradas", "Total de OT de mantenimiento correctivo cerradas", "n"),
            ("ot_mc_internas", "De las anteriores: OT correctivas realizadas por personal interno", "n"),
            ("ot_mc_externas", "De las anteriores: OT correctivas realizadas por empresa externa / SAT", "n"),
            ("ot_mc_mal_uso", "De las anteriores: OT correctivas cuyo motivo ha sido mal uso", "n"),
        ],
        "calc": lambda v: v["ot_mc_cerradas"],
        "multi": True,
    },
    "C-I02": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tasa de detección de fallos tras MP",
        "formula": "OT de reparación abiertas tras MP / OT de MP realizados × 100",
        "unidad": "%",
        "inputs": [
            ("ot_reparacion_post_mp", "OT de reparación abiertas tras un MP", "n"),
            ("ot_mp_realizados", "Total de OT de MP realizados", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["ot_reparacion_post_mp"], v["ot_mp_realizados"]) * 100,
    },
    "C-I03": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tasa de reparaciones solicitadas a equipos en garantía",
        "formula": "OT de reparación a equipos en garantía / Total de equipos en garantía × 100",
        "unidad": "%",
        "inputs": [
            ("ot_garantia", "OT de reparación abiertas a equipos en garantía", "n"),
            ("equipos_garantia", "Total de equipos en garantía", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["ot_garantia"], v["equipos_garantia"]) * 100,
    },
    "C-I04": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tiempo medio de reparación desde aceptación hasta resolución",
        "formula": "Σ días entre realización y aceptación / Nº de OT de reparación",
        "unidad": "días",
        "inputs": [
            ("suma_dias_reparacion", "Suma de días entre aceptación y realización", "d"),
            ("num_ot_reparacion", "Número de OT de reparación", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["suma_dias_reparacion"], v["num_ot_reparacion"]),
    },
    "C-I05": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tiempo de respuesta de avisos del SAT",
        "formula": "T_R24, T_R72 y T_R72m según avisos respondidos en ≤24 h, 24-72 h y >72 h",
        "unidad": "%",
        "inputs": [
            ("avisos_24", "Avisos respondidos en ≤24 h", "n"),
            ("avisos_72", "Avisos respondidos entre 24 y 72 h", "n"),
            ("avisos_mas_72", "Avisos respondidos en >72 h", "n"),
        ],
        "calc": lambda v: 100,
        "multi": True,
    },
    "C-I06": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tiempo de solución de avisos del SAT",
        "formula": "T_s24, T_s72 y T_s72m según avisos solucionados en ≤24 h, 24-72 h y >72 h",
        "unidad": "%",
        "inputs": [
            ("sol_24", "Avisos solucionados en ≤24 h", "n"),
            ("sol_72", "Avisos solucionados entre 24 y 72 h", "n"),
            ("sol_mas_72", "Avisos solucionados en >72 h", "n"),
        ],
        "calc": lambda v: 100,
        "multi": True,
    },
    "C-I07": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Tasa de gasto por reparación del equipamiento",
        "formula": "Gastos de reparación desde puesta en marcha / Compra e instalación × 100",
        "unidad": "%",
        "inputs": [
            ("gastos_reparacion", "Suma de gastos de reparación desde puesta en marcha", "eur"),
            ("coste_compra_instalacion", "Gasto de compra e instalación del equipo", "eur"),
        ],
        "calc": lambda v: dividir_seguro(v["gastos_reparacion"], v["coste_compra_instalacion"]) * 100,
    },
    "C-I08": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Relación horas de MC y horas efectivas",
        "formula": "Horas de MC / Horas efectivas trabajadas × 100",
        "unidad": "%",
        "inputs": [
            ("horas_mc", "Total horas dedicadas al mantenimiento correctivo", "h"),
            ("horas_efectivas", "Total horas efectivas trabajadas", "h"),
        ],
        "calc": lambda v: dividir_seguro(v["horas_mc"], v["horas_efectivas"]) * 100,
    },
    "C-I09": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Reincidencia en la reparación antes de los 2 meses",
        "formula": "Equipos con nueva OT antes de 2 meses / Equipos con OT de reparación × 100",
        "unidad": "%",
        "inputs": [
            ("equipos_reincidentes", "Equipos con OT abierta antes de 2 meses de cerrada la última OT", "n"),
            ("equipos_con_ot", "Total de equipos con OT de reparación", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["equipos_reincidentes"], v["equipos_con_ot"]) * 100,
    },
    "C-I10": {
        "categoria": "Mantenimiento correctivo",
        "nombre": "Total de días de parada por reparación de PSANI",
        "formula": "Σ días de parada por reparación",
        "unidad": "días",
        "inputs": [("dias_parada_reparacion", "Suma total de días de parada por reparación", "d")],
        "calc": lambda v: v["dias_parada_reparacion"],
    },
    "H-I01": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Número de reparaciones internas delimitado por fecha",
        "formula": "Σ OT de reparación ejecutadas por personal interno",
        "unidad": "OT",
        "inputs": [("ot_reparacion_interna", "OT de reparación ejecutadas por personal interno", "n")],
        "calc": lambda v: v["ot_reparacion_interna"],
    },
    "H-I02": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Horas trabajadas en reparaciones internas",
        "formula": "Σ horas registradas en OT de reparación internas",
        "unidad": "horas",
        "inputs": [("horas_rep_internas", "Horas registradas en reparaciones internas", "h")],
        "calc": lambda v: v["horas_rep_internas"],
    },
    "H-I03": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Número de reparaciones internas por trabajador",
        "formula": "Σ OT de reparación ejecutadas por cada trabajador interno",
        "unidad": "OT",
        "inputs": [("ot_rep_trabajador", "OT de reparación ejecutadas por el trabajador interno", "n")],
        "calc": lambda v: v["ot_rep_trabajador"],
    },
    "H-I04": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Horas trabajadas en reparaciones internas por trabajador",
        "formula": "Σ horas registradas en OT de reparación asignadas a un técnico",
        "unidad": "horas",
        "inputs": [("horas_rep_trabajador", "Horas de reparación asignadas al técnico", "h")],
        "calc": lambda v: v["horas_rep_trabajador"],
    },
    "H-I05": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Horas internas en mantenimiento preventivo",
        "formula": "Σ horas registradas en OT de MP ejecutadas por técnicos internos",
        "unidad": "horas",
        "inputs": [("horas_mp_interno", "Horas registradas en MP interno", "h")],
        "calc": lambda v: v["horas_mp_interno"],
    },
    "H-I06": {
        "categoria": "Actividad diferenciada interna",
        "nombre": "Horas internas en mantenimiento correctivo",
        "formula": "Σ horas registradas en OT de MC ejecutadas por técnicos internos",
        "unidad": "horas",
        "inputs": [("horas_mc_interno", "Horas registradas en MC interno", "h")],
        "calc": lambda v: v["horas_mc_interno"],
    },
    "H-I07": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Número de reparaciones correctivas externas",
        "formula": "Σ OT ejecutadas por empresas externas no cubiertas por contrato ni garantía",
        "unidad": "OT",
        "inputs": [("ot_rep_externas", "OT de reparación externas no cubiertas por contrato ni garantía", "n")],
        "calc": lambda v: v["ot_rep_externas"],
    },
    "H-I08": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Horas trabajadas en reparaciones externas",
        "formula": "Σ horas registradas en OT de reparación externas",
        "unidad": "horas",
        "inputs": [("horas_rep_externas", "Horas registradas en reparaciones externas", "h")],
        "calc": lambda v: v["horas_rep_externas"],
    },
    "H-I09": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Horas externas en MP sin contrato",
        "formula": "Σ horas registradas en OT de MP externas sin contrato",
        "unidad": "horas",
        "inputs": [("horas_mp_ext_sin_contrato", "Horas de MP externo sin contrato", "h")],
        "calc": lambda v: v["horas_mp_ext_sin_contrato"],
    },
    "H-I10": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Horas externas en MC en equipos sin contrato",
        "formula": "Σ horas registradas en OT de MC externas en equipos sin contrato",
        "unidad": "horas",
        "inputs": [("horas_mc_ext_sin_contrato", "Horas de MC externo en equipos sin contrato", "h")],
        "calc": lambda v: v["horas_mc_ext_sin_contrato"],
    },
    "H-I11": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Reparaciones correctivas realizadas en contrato de mantenimiento",
        "formula": "Σ OT de reparación ejecutadas por empresas externas en equipos cubiertos por contrato",
        "unidad": "OT",
        "inputs": [("ot_rep_contrato", "OT de reparación bajo contrato de mantenimiento", "n")],
        "calc": lambda v: v["ot_rep_contrato"],
    },
    "H-I12": {
        "categoria": "Actividad diferenciada externa",
        "nombre": "Reparaciones en garantía",
        "formula": "Σ OT de reparación ejecutadas en equipos cubiertos por garantía",
        "unidad": "OT",
        "inputs": [("ot_rep_garantia", "OT de reparación en equipos cubiertos por garantía", "n")],
        "calc": lambda v: v["ot_rep_garantia"],
    },
    "H-I13": {
        "categoria": "Indicadores de gasto interno",
        "nombre": "Coste total de mantenimiento interno",
        "formula": "Cap. I + Cap. II + Cap. VI",
        "unidad": "€",
        "inputs": [
            ("cap_i", "Capítulo I: personal", "eur"),
            ("cap_ii", "Capítulo II: repuestos/materiales/consumibles", "eur"),
            ("cap_vi", "Capítulo VI: inversión en equipamiento del servicio", "eur"),
        ],
        "calc": lambda v: v["cap_i"] + v["cap_ii"] + v["cap_vi"],
    },
    "H-I14": {
        "categoria": "Indicadores de gasto interno",
        "nombre": "Coste total de compras de material de repuesto",
        "formula": "Σ importe de compras de repuestos y consumibles",
        "unidad": "€",
        "inputs": [("importe_repuestos", "Importe total de compras de repuestos y consumibles", "eur")],
        "calc": lambda v: v["importe_repuestos"],
    },
    "H-I15": {
        "categoria": "Indicadores de gasto interno",
        "nombre": "Coste de horas preventivas y correctivas",
        "formula": "Nº de horas trabajadas × coste/hora del personal",
        "unidad": "€",
        "inputs": [
            ("horas_trabajadas", "Nº de horas trabajadas", "h"),
            ("coste_hora_personal", "Coste/hora del personal", "eur_h"),
        ],
        "calc": lambda v: v["horas_trabajadas"] * v["coste_hora_personal"],
    },
    "H-I16": {
        "categoria": "Indicadores de gasto externo",
        "nombre": "Coste de mantenimiento correctivo externo",
        "formula": "Σ importe facturado por OT externas de reparación",
        "unidad": "€",
        "inputs": [("importe_ot_externas", "Importe facturado por OT externas de reparación", "eur")],
        "calc": lambda v: v["importe_ot_externas"],
    },
    "H-I17": {
        "categoria": "Indicadores de gasto externo",
        "nombre": "Coste de contratos de mantenimiento",
        "formula": "Σ importe de contratos vigentes en el periodo",
        "unidad": "€",
        "inputs": [("importe_contratos", "Importe de contratos vigentes en el periodo", "eur")],
        "calc": lambda v: v["importe_contratos"],
    },
    "H-I18": {
        "categoria": "Indicadores de gasto externo",
        "nombre": "Coste total externo",
        "formula": "Contratos + intervenciones correctivas externas + actividades técnico-legales + otras intervenciones externas",
        "unidad": "€",
        "inputs": [
            ("coste_contratos", "Costes de contratos de mantenimiento", "eur"),
            ("coste_correctivas_ext", "Costes de intervenciones correctivas externas", "eur"),
            ("coste_tecnico_legales", "Costes de actividades técnico-legales", "eur"),
            ("coste_otras_ext", "Otras intervenciones externas", "eur"),
        ],
        "calc": lambda v: v["coste_contratos"] + v["coste_correctivas_ext"] + v["coste_tecnico_legales"] + v["coste_otras_ext"],
    },
    "H-I19": {
        "categoria": "Indicadores de gasto externo",
        "nombre": "Coste medio de reparación externa",
        "formula": "Gasto total en reparaciones externas / Nº total de reparaciones externas",
        "unidad": "€/reparación",
        "inputs": [
            ("gasto_rep_externas", "Gasto total en reparaciones externas", "eur"),
            ("num_rep_externas", "Número total de reparaciones externas", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["gasto_rep_externas"], v["num_rep_externas"]),
    },
    "H-I20": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Relación de horas efectivas internas respecto a horas totales",
        "formula": "Σ horas registradas en OT internas × 100 / Σ horas jornada laboral anual legal",
        "unidad": "%",
        "inputs": [
            ("horas_ot_internas", "Horas registradas en OT internas", "h"),
            ("horas_jornada_legal", "Horas de jornada laboral anual legal", "h"),
        ],
        "calc": lambda v: dividir_seguro(v["horas_ot_internas"], v["horas_jornada_legal"]) * 100,
    },
    "H-I21": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Relación de horas preventivas internas respecto a horas efectivas",
        "formula": "Σ horas preventivas / Σ horas efectivas totales × 100",
        "unidad": "%",
        "inputs": [
            ("horas_preventivas", "Horas preventivas", "h"),
            ("horas_efectivas_totales", "Horas efectivas totales", "h"),
        ],
        "calc": lambda v: dividir_seguro(v["horas_preventivas"], v["horas_efectivas_totales"]) * 100,
    },
    "H-I22": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Relación de intervenciones de MP respecto a intervenciones totales",
        "formula": "Nº intervenciones MP interno / Nº total OT internas × 100",
        "unidad": "%",
        "inputs": [
            ("interv_mp_interno", "Intervenciones de MP interno", "n"),
            ("ot_internas_totales", "Total de OT de intervenciones internas", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["interv_mp_interno"], v["ot_internas_totales"]) * 100,
    },
    "H-I23": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Relación de intervenciones de MC interno respecto a intervenciones totales",
        "formula": "Nº OT de MC internas / Nº total OT internas × 100",
        "unidad": "%",
        "inputs": [
            ("ot_mc_internas", "OT de mantenimiento correctivo internas", "n"),
            ("ot_internas_totales", "Total de OT de intervenciones internas", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["ot_mc_internas"], v["ot_internas_totales"]) * 100,
    },
    "H-I24": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Reparaciones internas pendientes de cerrar por rango temporal",
        "formula": "Recuento de OT internas correctivas abiertas por rangos N1-N5",
        "unidad": "OT",
        "inputs": [
            ("n1", "N1: 0-2 días", "n"),
            ("n2", "N2: <7 días", "n"),
            ("n3", "N3: <15 días", "n"),
            ("n4", "N4: <30 días", "n"),
            ("n5", "N5: >30 días", "n"),
        ],
        "calc": lambda v: v["n1"] + v["n2"] + v["n3"] + v["n4"] + v["n5"],
    },
    "H-I25": {
        "categoria": "Indicadores de efectividad internos",
        "nombre": "Reparaciones internas cerradas por rango temporal",
        "formula": "Recuento de OT internas correctivas cerradas por rangos N1-N5",
        "unidad": "OT",
        "inputs": [
            ("n1", "N1: 0-2 días", "n"),
            ("n2", "N2: 3-7 días", "n"),
            ("n3", "N3: 8-15 días", "n"),
            ("n4", "N4: 16-30 días", "n"),
            ("n5", "N5: >30 días", "n"),
        ],
        "calc": lambda v: v["n1"] + v["n2"] + v["n3"] + v["n4"] + v["n5"],
    },
    "H-I26": {
        "categoria": "Indicadores de efectividad externos",
        "nombre": "Reparaciones externas pendientes de cerrar por rango temporal",
        "formula": "Recuento de OT externas correctivas abiertas por rangos N1-N5",
        "unidad": "OT",
        "inputs": [
            ("n1", "N1: 0-2 días", "n"),
            ("n2", "N2: <7 días", "n"),
            ("n3", "N3: <15 días", "n"),
            ("n4", "N4: <30 días", "n"),
            ("n5", "N5: >30 días", "n"),
        ],
        "calc": lambda v: v["n1"] + v["n2"] + v["n3"] + v["n4"] + v["n5"],
    },
    "H-I27": {
        "categoria": "Indicadores de efectividad externos",
        "nombre": "Reparaciones externas cerradas de MC por rango temporal",
        "formula": "Recuento de OT externas correctivas cerradas por rangos N1-N5",
        "unidad": "OT",
        "inputs": [
            ("n1", "N1: 0-2 días", "n"),
            ("n2", "N2: 3-7 días", "n"),
            ("n3", "N3: 8-15 días", "n"),
            ("n4", "N4: 16-30 días", "n"),
            ("n5", "N5: >30 días", "n"),
        ],
        "calc": lambda v: v["n1"] + v["n2"] + v["n3"] + v["n4"] + v["n5"],
    },
    "H-I28": {
        "categoria": "Indicadores de efectividad externos",
        "nombre": "Tasa de cumplimiento de plazos de reparación externa",
        "formula": "OT de MC externo cerradas dentro del plazo / Total de OT de MC externo cerradas × 100",
        "unidad": "%",
        "inputs": [
            ("ot_ext_en_plazo", "OT de MC externo cerradas dentro del plazo", "n"),
            ("ot_ext_cerradas", "Total de OT de MC externo cerradas", "n"),
        ],
        "calc": lambda v: dividir_seguro(v["ot_ext_en_plazo"], v["ot_ext_cerradas"]) * 100,
    },
    "H-I29": {
        "categoria": "Indicadores de efectividad externos",
        "nombre": "Coste medio de hora de trabajo externo",
        "formula": "Coste total de mano de obra externa / Nº total de horas efectivas externas",
        "unidad": "€/h",
        "inputs": [
            ("coste_mano_obra_ext", "Coste total de mano de obra externa", "eur"),
            ("horas_efectivas_ext", "Horas efectivas externas registradas", "h"),
        ],
        "calc": lambda v: dividir_seguro(v["coste_mano_obra_ext"], v["horas_efectivas_ext"]),
    },
}


# ============================================================
# INTERPRETACIÓN DE INDICADORES SEGÚN ESTÁNDARES DE LA GUÍA SEEIC
# ============================================================

ESTANDARES_INDICADORES_SEEIC = {

    "A-I01": {
        "texto": "No aplica. Valor absoluto de estructura: conteo de PSANI inventariados. La guía recomienda segmentar por ubicación, tipo de tecnología, situación y estado.",
        "tipo": "sin_umbral",
        "cumple": "Indicador registrado. Úselo como base de control del patrimonio tecnológico y como denominador de otros indicadores de inventario.",
        "no_cumple": "Indicador registrado. Úselo como base de control del patrimonio tecnológico y como denominador de otros indicadores de inventario.",
    },
    "A-I02": {
        "texto": "Estándar ≥ 85% para tasa de localización por Unidad Asistencial.",
        "tipo": "min",
        "valor": 85,
        "cumple": "Cumple el estándar SEEIC ≥ 85%. Indica buen control del inventario y de la movilidad de equipos en la unidad asistencial.",
        "no_cumple": "No alcanza el estándar SEEIC ≥ 85%. Puede indicar problemas de localización, movilidad no controlada, pérdida, robo o uso inadecuado de equipos.",
    },
    "A-I03": {
        "texto": "No aplica. Valor absoluto: total de PSANI incluidos en el PIMP. La guía recomienda considerar criterios como Valor de Gestión del Equipo ≥ 12 para decidir inclusión prioritaria.",
        "tipo": "sin_umbral",
        "cumple": "Indicador registrado. Sirve para conocer el volumen de equipos incorporados al PIMP y estimar carga de trabajo preventiva.",
        "no_cumple": "Indicador registrado. Sirve para conocer el volumen de equipos incorporados al PIMP y estimar carga de trabajo preventiva.",
    },
    "A-I04": {
        "texto": "No aplica como umbral numérico. La guía recomienda analizar la inclusión en PIMP según criterios de riesgo y Valor de Gestión del Equipo ≥ 12 o el modelo elegido por el servicio.",
        "tipo": "sin_umbral",
        "cumple": "Indicador calculado. Interprete el porcentaje junto con el análisis de riesgo y los criterios de inclusión del PIMP definidos por el servicio.",
        "no_cumple": "Indicador calculado. Interprete el porcentaje junto con el análisis de riesgo y los criterios de inclusión del PIMP definidos por el servicio.",
    },
    "A-I05": {
        "texto": "La guía indica población del 100% de los equipos incluidos en el PIMP, sin fijar umbral numérico explícito. Se espera análisis de riesgo documentado para priorizar PSANI críticos, de alto riesgo o soporte vital.",
        "tipo": "min",
        "valor": 100,
        "cumple": "Cobertura completa: todos los PSANI incluidos en el PIMP tienen análisis de riesgo documentado.",
        "no_cumple": "No alcanza el 100% de cobertura de análisis de riesgo en PSANI incluidos en PIMP. La falta de análisis en equipos críticos puede comprometer seguridad clínica y fiabilidad tecnológica.",
    },
    "A-I06": {
        "texto": "No aplica como umbral numérico. La guía recomienda análisis mensual para centros con alta rotación, trimestral como estándar para la mayoría de hospitales y anual para informes estratégicos/auditoría.",
        "tipo": "sin_umbral",
        "cumple": "Indicador registrado. Analice las altas por periodo, ubicación, situación y motivo para controlar crecimiento del parque tecnológico.",
        "no_cumple": "Indicador registrado. Analice las altas por periodo, ubicación, situación y motivo para controlar crecimiento del parque tecnológico.",
    },
    "A-I07": {
        "texto": "Estándar ≥ 85% para verificación documentada al alta de PSANI.",
        "tipo": "min",
        "valor": 85,
        "cumple": "Cumple el estándar SEEIC ≥ 85%. La incorporación de equipos presenta buena trazabilidad y verificación al alta.",
        "no_cumple": "No alcanza el estándar SEEIC ≥ 85%. Conviene reforzar la lista de verificación al alta para reducir riesgos de incorporación en condiciones inadecuadas.",
    },
    "A-I08": {
        "texto": "No aplica. Valor absoluto: total de bajas de equipos/dispositivos. La guía recomienda segmentar por ubicación y motivo de baja: obsolescencia tecnológica, fallo continuado o pérdida.",
        "tipo": "sin_umbral",
        "cumple": "Indicador registrado. Analice las bajas junto con altas y reubicaciones para controlar el ciclo de vida y la renovación del parque tecnológico.",
        "no_cumple": "Indicador registrado. Analice las bajas junto con altas y reubicaciones para controlar el ciclo de vida y la renovación del parque tecnológico.",
    },
    "A-I09": {
        "texto": "No aplica. Valor absoluto: total de reubicaciones. La guía recomienda analizarlo junto con altas, bajas y localización.",
        "tipo": "sin_umbral",
        "cumple": "Indicador registrado. Ayuda a valorar trazabilidad, movilidad y distribución del equipamiento dentro del centro.",
        "no_cumple": "Indicador registrado. Ayuda a valorar trazabilidad, movilidad y distribución del equipamiento dentro del centro.",
    },
    "A-I10": {
        "texto": "No aplica. Cada centro aplica su hoja de ruta digital. Se recomienda segmentar por criticidad y usarlo para optimizar flotas móviles.",
        "tipo": "sin_umbral",
        "cumple": "Indicador calculado. Refleja el grado de digitalización del inventario mediante trazabilidad en tiempo real.",
        "no_cumple": "Indicador calculado. Refleja el grado de digitalización del inventario mediante trazabilidad en tiempo real.",
    },
    "A-I11": {
        "texto": "No aplica. Cada centro aplica su hoja de ruta digital. Se recomienda clasificar por LAN, Wi-Fi o VLAN clínica.",
        "tipo": "sin_umbral",
        "cumple": "Indicador calculado. Refleja el nivel de integración digital del equipamiento con red o sistemas departamentales.",
        "no_cumple": "Indicador calculado. Refleja el nivel de integración digital del equipamiento con red o sistemas departamentales.",
    },
    "A-I12": {
        "texto": "No aplica. Cada centro aplica su hoja de ruta digital. La guía indica que mide madurez de monitorización avanzada y mantenimiento predictivo.",
        "tipo": "sin_umbral",
        "cumple": "Indicador calculado. Refleja la capacidad de monitorización online de estado, alarmas, rendimiento o consumibles.",
        "no_cumple": "Indicador calculado. Refleja la capacidad de monitorización online de estado, alarmas, rendimiento o consumibles.",
    },
    "A-I13": {
        "texto": "Estándar ≥ 95% de equipos conectados a la red con medidas activas de ciberseguridad, alineado con ENS.",
        "tipo": "min",
        "valor": 95,
        "cumple": "Cumple el estándar SEEIC ≥ 95%. Buen nivel de protección de ciberseguridad en PSANI conectados.",
        "no_cumple": "No alcanza el estándar SEEIC ≥ 95%. Conviene revisar segmentación, autenticación, firewalls, antimalware, firmware e instrucciones del fabricante.",
    },
    "B-I03": {
        "texto": "Estándar global ≥ 80%. Servicios Centrales ≥ 90%; resto de servicios ≥ 70%; interno/externo ≥ 80%.",
        "tipo": "min",
        "valor": 80,
        "cumple": "Cumple el estándar global SEEIC de mantenimiento preventivo. Refleja buena adherencia al PIMP.",
        "no_cumple": "No alcanza el estándar global SEEIC ≥ 80%. Puede indicar desviaciones del PIMP que comprometan disponibilidad o seguridad.",
    },
    "B-I04": {
        "texto": "Estándar ≤ 5%.",
        "tipo": "max",
        "valor": 5,
        "cumple": "Cumple el estándar SEEIC: la no disponibilidad del PSANI no supera el 5%.",
        "no_cumple": "Supera el estándar SEEIC ≤ 5%. Conviene mejorar la coordinación con las unidades asistenciales y la planificación del PIMP.",
    },
    "B-I05": {
        "texto": "Estándar personal interno: 100%.",
        "tipo": "min",
        "valor": 100,
        "cumple": "Cumple el estándar SEEIC para personal interno: planificación ejecutada al 100%.",
        "no_cumple": "No alcanza el estándar SEEIC del 100% para mantenimiento preventivo interno por técnico. Revisar planificación, carga de trabajo o ejecución.",
    },
    "B-I06": {
        "texto": "Estándar servicio técnico autorizado: 100%.",
        "tipo": "min",
        "valor": 100,
        "cumple": "Cumple el estándar SEEIC para mantenimiento preventivo externo por STA: 100% de cumplimiento.",
        "no_cumple": "No alcanza el estándar SEEIC del 100% para STA. Revisar obligaciones contractuales, planificación o ejecución del proveedor.",
    },
    "B-I07": {
        "texto": "Estándar ≥ 30% de horas dedicadas a mantenimiento preventivo sobre horas laborales.",
        "tipo": "min",
        "valor": 30,
        "cumple": "Cumple el estándar SEEIC: el mantenimiento preventivo alcanza al menos el 30% de las horas laborales, coherente con una gestión orientada a prevención.",
        "no_cumple": "No alcanza el estándar SEEIC ≥ 30%. Puede indicar baja dedicación preventiva y necesidad de reequilibrar la carga frente a correctivo, inventario u otras actividades.",
    },
    "C-I03": {
        "texto": "Estándar ≤ 1%.",
        "tipo": "max",
        "valor": 1,
        "cumple": "Cumple el estándar SEEIC: baja tasa de reparaciones en garantía, compatible con buena fiabilidad de la tecnología adquirida.",
        "no_cumple": "Supera el estándar SEEIC ≤ 1%. Puede indicar problemas de fabricación, instalación, capacitación de usuarios o fiabilidad del proveedor.",
    },
    "C-I04": {
        "texto": "Estándar global ≤ 4 días laborables. Servicios Centrales: interno ≤ 3 días y externo ≤ 3 días. Resto de servicios: interno ≤ 5 días y externo ≤ 3 días.",
        "tipo": "max",
        "valor": 4,
        "cumple": "Cumple el estándar global SEEIC de tiempo medio de reparación ≤ 4 días laborables.",
        "no_cumple": "Supera el estándar global SEEIC ≤ 4 días laborables. Conviene revisar demoras por aceptación, reparación, repuestos, SAT o cierre de OT.",
    },
    "C-I07": {
        "texto": "Referencia crítica habitual: gasto acumulado entre el 50% y el 70% del coste inicial.",
        "tipo": "rango_critico",
        "valor": (50, 70),
        "cumple": "El gasto acumulado no alcanza el rango crítico habitual del 50-70% del coste inicial.",
        "no_cumple": "El gasto acumulado entra o supera el rango crítico habitual del 50-70% del coste inicial. Conviene valorar obsolescencia y renovación.",
    },
    "C-I08": {
        "texto": "Estándar ≤ 40% del total de horas efectivas.",
        "tipo": "max",
        "valor": 40,
        "cumple": "Cumple el estándar SEEIC: el correctivo no supera el 40% de las horas efectivas.",
        "no_cumple": "Supera el estándar SEEIC ≤ 40%. Puede evidenciar exceso de fallos, falta de planificación preventiva o infrautilización de soporte externo.",
    },
    "H-I21": {
        "texto": "Estándar > 60%.",
        "tipo": "min_estricto",
        "valor": 60,
        "cumple": "Cumple el estándar SEEIC: proporción suficiente de horas preventivas, orientada a anticipación de fallos.",
        "no_cumple": "No supera el estándar SEEIC > 60%. Puede indicar predominio de actividad correctiva o planificación preventiva insuficiente.",
    },
    "H-I22": {
        "texto": "Estándar > 60%.",
        "tipo": "min_estricto",
        "valor": 60,
        "cumple": "Cumple el estándar SEEIC: peso preventivo adecuado dentro de las intervenciones internas.",
        "no_cumple": "No supera el estándar SEEIC > 60%. Un valor bajo puede indicar exceso de correctivos o deficiencia de planificación preventiva.",
    },
    "H-I23": {
        "texto": "Estándar ≤ 40%.",
        "tipo": "max",
        "valor": 40,
        "cumple": "Cumple el estándar SEEIC: el peso del correctivo interno se mantiene en el umbral recomendado.",
        "no_cumple": "Supera el estándar SEEIC ≤ 40%. Puede reflejar tendencia reactiva, obsolescencia o debilidad del mantenimiento preventivo.",
    },
    "H-I28": {
        "texto": "Estándar ≥ 85% de OT externas cerradas dentro del plazo establecido.",
        "tipo": "min",
        "valor": 85,
        "cumple": "Cumple el estándar SEEIC: nivel adecuado de cumplimiento de plazos por empresas externas.",
        "no_cumple": "No alcanza el estándar SEEIC ≥ 85%. La guía recomienda revisar acuerdos contractuales o rendimiento del proveedor.",
    },
}

ESTANDARES_MULTI_INDICADORES_SEEIC = {
    "C-I05": {
        "texto": "Estándar: TR24 ≥ 30%, TR72 ≤ 40%, TR72m ≤ 40%.",
        "campos": {"T_24_%": (">=", 30), "T_72_%": ("<=", 40), "T_mas_72_%": ("<=", 40)},
        "cumple": "Cumple los estándares SEEIC de tiempo de respuesta del SAT.",
        "no_cumple": "No cumple todos los estándares SEEIC de tiempo de respuesta del SAT. Revisar capacidad de respuesta del proveedor.",
    },
    "C-I06": {
        "texto": "Estándar: Ts24 ≥ 30%, Ts72 ≤ 40%, Ts72m < 40%.",
        "campos": {"Ts_24_%": (">=", 30), "Ts_72_%": ("<=", 40), "Ts_mas_72_%": ("<", 40)},
        "cumple": "Cumple los estándares SEEIC de tiempo de solución del SAT.",
        "no_cumple": "No cumple todos los estándares SEEIC de tiempo de solución del SAT. Revisar resolución de avisos, contrato o desempeño del proveedor.",
    },
}


def _cumple_comparacion(valor, tipo, umbral):
    if tipo == "sin_umbral":
        return True
    if tipo == "min":
        return valor >= umbral
    if tipo == "min_estricto":
        return valor > umbral
    if tipo == "max":
        return valor <= umbral
    if tipo == "rango_critico":
        bajo, alto = umbral
        return valor < bajo
    return None


def interpretar_resultado_indicador(codigo, resultados):
    """Devuelve estándar SEEIC y explicación del resultado para añadir al Excel."""
    if codigo in ESTANDARES_MULTI_INDICADORES_SEEIC:
        regla = ESTANDARES_MULTI_INDICADORES_SEEIC[codigo]
        comprobaciones = []
        for campo, (op, umbral) in regla["campos"].items():
            valor = resultados.get(campo)
            if valor is None:
                continue
            if op == ">=":
                comprobaciones.append(valor >= umbral)
            elif op == "<=":
                comprobaciones.append(valor <= umbral)
            elif op == "<":
                comprobaciones.append(valor < umbral)
        cumple = bool(comprobaciones) and all(comprobaciones)
        detalles = []
        for campo, (op, umbral) in regla["campos"].items():
            if campo not in resultados:
                continue
            valor = resultados[campo]
            ok = (valor >= umbral) if op == ">=" else (valor <= umbral if op == "<=" else valor < umbral)
            detalles.append(f"{campo}={valor}% frente a {op}{umbral}: {'cumple' if ok else 'no cumple'}")
        base = regla["cumple"] if cumple else regla["no_cumple"]
        if detalles:
            base = base + " Detalle: " + "; ".join(detalles) + "."
        return regla["texto"], base

    regla = ESTANDARES_INDICADORES_SEEIC.get(codigo)
    if not regla:
        return (
            "No aplica / no definido en la guía para este indicador.",
            "La guía no fija un umbral numérico para este indicador; se recomienda analizarlo por histórico del centro, tipo de equipo, servicio o proveedor cuando proceda.",
        )

    if regla.get("tipo") == "sin_umbral":
        return regla["texto"], regla["cumple"]

    valor = resultados.get("Resultado principal")
    if valor is None:
        return regla["texto"], "No se ha podido interpretar porque no existe resultado principal."

    cumple = _cumple_comparacion(valor, regla["tipo"], regla["valor"])
    return regla["texto"], regla["cumple"] if cumple else regla["no_cumple"]

def calcular_indicador_gestion(codigo, valores):
    ind = INDICADORES_GESTION[codigo]
    if codigo == "C-I01":
        total = valores.get("ot_mc_cerradas", 0)
        if total == 0:
            raise ValueError("El total de OT correctivas cerradas no puede ser 0.")
        internas = valores.get("ot_mc_internas", 0)
        externas = valores.get("ot_mc_externas", 0)
        mal_uso = valores.get("ot_mc_mal_uso", 0)
        if internas + externas > total:
            raise ValueError("La suma de OT internas y externas no puede superar el total de OT correctivas cerradas.")
        if mal_uso > total:
            raise ValueError("Las OT por mal uso no pueden superar el total de OT correctivas cerradas.")
        return {
            "Resultado principal": round(total, 2),
            "Interno_%": round(internas / total * 100, 2),
            "Externo_%": round(externas / total * 100, 2),
            "Mal_uso_%": round(mal_uso / total * 100, 2),
        }
    if ind.get("multi") and codigo in ["C-I05", "C-I06"]:
        total = sum(valores.values())
        if total == 0:
            raise ValueError("El total de avisos no puede ser 0.")
        if codigo == "C-I05":
            return {
                "Resultado principal": round(total, 2),
                "T_24_%": round(valores["avisos_24"] / total * 100, 2),
                "T_72_%": round(valores["avisos_72"] / total * 100, 2),
                "T_mas_72_%": round(valores["avisos_mas_72"] / total * 100, 2),
            }
        return {
            "Resultado principal": round(total, 2),
            "Ts_24_%": round(valores["sol_24"] / total * 100, 2),
            "Ts_72_%": round(valores["sol_72"] / total * 100, 2),
            "Ts_mas_72_%": round(valores["sol_mas_72"] / total * 100, 2),
        }
    return {"Resultado principal": round(ind["calc"](valores), 2)}
def pagina_indicadores_gestion():
    st.title("Guía de Indicadores de Gestión de los Servicios de Electromedicina")
    st.write("Selecciona un indicador, introduce los datos y añade el resultado a la tabla acumulada.")

    categorias = ["Todas"] + sorted(set(i["categoria"] for i in INDICADORES_GESTION.values()))
    categoria = st.selectbox("Bloque de indicadores", categorias, key="ind_categoria")

    codigos = [c for c, i in INDICADORES_GESTION.items() if categoria == "Todas" or i["categoria"] == categoria]
    codigos = sorted(codigos)

    codigo = st.selectbox(
        "Indicador",
        codigos,
        format_func=lambda c: f"{c} - {INDICADORES_GESTION[c]['nombre']}",
        key="ind_codigo"
    )

    indicador = INDICADORES_GESTION[codigo]

    st.info(f"""
**{codigo} - {indicador['nombre']}**

**Qué mide:** {indicador['nombre']} dentro del bloque {indicador['categoria']}.

**Cómo se calcula:** {indicador['formula']}

**Unidad del resultado:** {indicador['unidad']}
""")
    estandar_visible = ESTANDARES_INDICADORES_SEEIC.get(codigo, ESTANDARES_MULTI_INDICADORES_SEEIC.get(codigo, {"texto": "No aplica / no definido en la guía para este indicador."}))["texto"]
    st.caption(f"Estándar guía SEEIC: {estandar_visible}")
    st.caption(ayuda_resultado_indicador(codigo))

    with st.form("formulario_indicadores"):
        st.subheader("Datos del cálculo")
        periodo = st.text_input("Periodo de análisis", value="Anual", key="ind_periodo")
        ambito = st.text_input("Ámbito / centro / servicio / equipo", value="General", key="ind_ambito")

        valores = {}
        cols = st.columns(2)
        for idx, (clave, etiqueta, tipo) in enumerate(indicador["inputs"]):
            sufijo = {"eur":"€", "eur_h":"€/h", "h":"h", "d":"días", "n":""}.get(tipo, "")
            with cols[idx % 2]:
                ayuda_campo = ayuda_input_indicador(clave, etiqueta, tipo)
                valores[clave] = st.number_input(
                    etiqueta,
                    min_value=0.0,
                    value=0.0,
                    step=1.0 if tipo in ["n", "d", "h"] else 100.0,
                    key=f"{codigo}_{clave}",
                    help=ayuda_campo,
                    format="%g"
                )
                st.caption("ℹ️ " + ayuda_campo)
                if sufijo:
                    st.caption(f"Unidad de entrada: {sufijo}")

        calcular = st.form_submit_button("Calcular y añadir indicador")

    if calcular:
        try:
            resultados = calcular_indicador_gestion(codigo, valores)
            estandar_seeic, descripcion_resultado = interpretar_resultado_indicador(codigo, resultados)
            fila = {
                "Código": codigo,
                "Indicador": indicador["nombre"],
                "Categoría": indicador["categoria"],
                "Periodo": periodo,
                "Ámbito": ambito,
                "Fórmula": indicador["formula"],
                "Unidad": indicador["unidad"],
                "Estándar_guía_SEEIC": estandar_seeic,
                "Descripción_resultado": descripcion_resultado,
            }
            fila.update(valores)
            fila.update(resultados)
            st.session_state.tabla_indicadores.append(fila)
            st.success("Indicador añadido correctamente")
        except Exception as error:
            st.error(str(error))

    if len(st.session_state.tabla_indicadores) > 0:
        st.subheader("Tabla acumulada de indicadores")
        df = pd.DataFrame(st.session_state.tabla_indicadores)
        st.dataframe(df)
        archivo_excel = convertir_a_excel(df, "Indicadores_Gestion")
        st.download_button(
            label="Descargar Excel con indicadores",
            data=archivo_excel,
            file_name="resultado_indicadores_gestion_electromedicina.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="descargar_indicadores"
        )
        boton_descargar_word(
            df,
            "Indicadores_Gestion",
            "informe_indicadores_gestion_SEEIC.docx",
            "descargar_word_indicadores"
        )
        if st.button("Borrar tabla", key="borrar_indicadores"):
            st.session_state.tabla_indicadores = []
            rerun_app()
    else:
        st.info("Todavía no has añadido ningún indicador.")

    with st.expander("Ver listado completo de fórmulas incluidas"):
        resumen = pd.DataFrame([
            {"Código": c, "Categoría": i["categoria"], "Indicador": i["nombre"], "Fórmula": i["formula"], "Unidad": i["unidad"], "Estándar_guía_SEEIC": ESTANDARES_INDICADORES_SEEIC.get(c, ESTANDARES_MULTI_INDICADORES_SEEIC.get(c, {"texto": "No aplica / no definido"}))["texto"]}
            for c, i in INDICADORES_GESTION.items()
        ])
        st.dataframe(resumen)


# ============================================================
# 5. PÁGINAS SIMPLES QUE FALTABAN EN EL ARCHIVO ORIGINAL
# ============================================================

def descripcion_prioridad(valor):
    if valor >= 8:
        return "Prioridad alta: conviene actuar o revisar la decisión cuanto antes."
    if valor >= 5:
        return "Prioridad media: requiere seguimiento y comparación con otros equipos."
    return "Prioridad baja: no parece una actuación urgente con los datos introducidos."


def pagina_prioridad_estrategica():
    st.title("IPS / IPA / IPI - Prioridad estratégica")
    st.info(
        "Esta pestaña permite registrar una valoración sencilla de prioridad. "
        "Sirve para comparar equipos cuando se quiere ordenar la urgencia de actuación."
    )
    mostrar_escala("Cómo rellenar IPS / IPA / IPI", ESCALA_PRIORIDAD_TEXTO)

    with st.form("formulario_prioridad"):
        dispositivo = seleccionar_dispositivo(key="prioridad_dispositivo")
        ips = st.number_input(
            "IPS - Impacto sobre la seguridad",
            min_value=0.0, max_value=10.0, value=5.0, step=1.0,
            help="Estima cuánto afecta el equipo a la seguridad del paciente o del usuario. En esta pestaña valores altos elevan la prioridad.",
            key="prioridad_ips",
        format="%g"
)

        ipa = st.number_input(
            "IPA - Impacto asistencial",
            min_value=0.0, max_value=10.0, value=5.0, step=1.0,
            help="Estima cuánto afecta el equipo a la actividad clínica. Valores altos indican mayor impacto asistencial.",
            key="prioridad_ipa",
        format="%g"
)

        ipi = st.number_input(
            "IPI - Impacto institucional / estratégico",
            min_value=0.0, max_value=10.0, value=5.0, step=1.0,
            help="Valora la relevancia estratégica u organizativa del equipo. Valores altos elevan la prioridad.",
            key="prioridad_ipi",
        format="%g"
)

        calcular = st.form_submit_button("Calcular y añadir prioridad")

    if calcular:
        resultado = round((ips + ipa + ipi) / 3, 2)
        st.session_state.tabla_prioridad.append({
            "Dispositivo": dispositivo,
            "IPS": ips,
            "IPA": ipa,
            "IPI": ipi,
            "Prioridad": resultado,
            "Estándar_guía_SEEIC": CRITERIO_PRIORIDAD_SEEIC,
            "Descripción_resultado": descripcion_prioridad(resultado),
        })
        st.success("Prioridad añadida correctamente")

    if st.session_state.tabla_prioridad:
        df = pd.DataFrame(st.session_state.tabla_prioridad)
        st.dataframe(df)
        archivo_excel = convertir_a_excel(df, "Prioridad")
        st.download_button("Descargar Excel de prioridad", archivo_excel, "resultado_prioridad.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        boton_descargar_word(df, "Prioridad", "informe_prioridad_SEEIC.docx", "descargar_word_prioridad")
        if st.button("Borrar tabla", key="borrar_prioridad"):
            st.session_state.tabla_prioridad = []
            rerun_app()


def descripcion_idoneidad(valor):
    if valor > 0:
        return "Idoneidad por encima del requisito: el activo supera el nivel requerido en la guía."
    if valor == 0:
        return "Idoneidad adecuada: corresponde al desempeño requerido según la guía."
    return "Idoneidad insuficiente: la guía indica que valores -1 o -2 requieren acción sobre el activo."


def pagina_idoneidad():
    st.title("Idoneidad para el propósito")
    st.info(
        "Esta pestaña valora si el equipo sigue siendo adecuado para el uso clínico previsto. "
        "Combina operación, mantenibilidad y función."
    )
    mostrar_escala("Cómo rellenar idoneidad según la guía SEEIC", ESCALA_IDONEIDAD_TEXTO)

    with st.form("formulario_idoneidad"):
        dispositivo = seleccionar_dispositivo(key="idoneidad_dispositivo")
        operacion = st.number_input(
            "Operación (-2 a +2)",
            min_value=-2.0, max_value=2.0, value=0.0, step=1.0,
            help="Evalúa rendimiento, fiabilidad, cumplimiento legal/normativo y coste operativo. 0 = cumple el desempeño requerido; -1 o -2 requieren acción.",
            key="idoneidad_operacion",
        format="%g"
)

        mantenibilidad = st.number_input(
            "Mantenibilidad (-2 a +2)",
            min_value=-2.0, max_value=2.0, value=0.0, step=1.0,
            help="Evalúa estado de reparación, desgaste, piezas, corrosión, acabados y soporte/vulnerabilidades de software. 0 = cumple; -1 o -2 requieren acción.",
            key="idoneidad_mantenibilidad",
        format="%g"
)

        funcion = st.number_input(
            "Función (-2 a +2)",
            min_value=-2.0, max_value=2.0, value=0.0, step=1.0,
            help="Evalúa si entrega el diagnóstico, terapia o intervención requerida. 0 = corresponde a la función requerida; -1 o -2 requieren acción.",
            key="idoneidad_funcion",
        format="%g"
)

        calcular = st.form_submit_button("Calcular y añadir idoneidad")

    if calcular:
        resultado = round((operacion + mantenibilidad + funcion) / 3, 2)
        st.session_state.tabla_idoneidad.append({
            "Dispositivo": dispositivo,
            "Operación": operacion,
            "Mantenibilidad": mantenibilidad,
            "Función": funcion,
            "Idoneidad": resultado,
            "Estándar_guía_SEEIC": CRITERIO_IDONEIDAD_SEEIC,
            "Descripción_resultado": descripcion_idoneidad(resultado),
        })
        st.success("Idoneidad añadida correctamente")

    if st.session_state.tabla_idoneidad:
        df = pd.DataFrame(st.session_state.tabla_idoneidad)
        st.dataframe(df)
        archivo_excel = convertir_a_excel(df, "Idoneidad")
        st.download_button("Descargar Excel de idoneidad", archivo_excel, "resultado_idoneidad.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        boton_descargar_word(df, "Idoneidad", "informe_idoneidad_SEEIC.docx", "descargar_word_idoneidad")
        if st.button("Borrar tabla", key="borrar_idoneidad"):
            st.session_state.tabla_idoneidad = []
            rerun_app()


MATRIZ_RIESGO_SEEIC = {
    "Extrema": {"Inusual": "Nivel 2", "Poco probable": "Nivel 2", "Posible": "Nivel 1", "Probable": "Nivel 1", "Casi segura": "Nivel 1"},
    "Importante": {"Inusual": "Nivel 3", "Poco probable": "Nivel 2", "Posible": "Nivel 2", "Probable": "Nivel 1", "Casi segura": "Nivel 1"},
    "Moderada": {"Inusual": "Nivel 4", "Poco probable": "Nivel 3", "Posible": "Nivel 2", "Probable": "Nivel 2", "Casi segura": "Nivel 1"},
    "Menor": {"Inusual": "Nivel 4", "Poco probable": "Nivel 4", "Posible": "Nivel 3", "Probable": "Nivel 3", "Casi segura": "Nivel 2"},
    "Insignificante": {"Inusual": "Nivel 4", "Poco probable": "Nivel 4", "Posible": "Nivel 4", "Probable": "Nivel 3", "Casi segura": "Nivel 3"},
}

def descripcion_riesgo(valor):
    return {
        "Nivel 1": "Riesgo crítico más alto: actuación prioritaria.",
        "Nivel 2": "Riesgo alto: requiere medidas de control y seguimiento estrecho.",
        "Nivel 3": "Riesgo moderado: seguimiento y control proporcionado.",
        "Nivel 4": "Riesgo bajo: seguimiento ordinario.",
    }.get(valor, "Riesgo no clasificado.")


def pagina_riesgo():
    st.title("Evaluación de riesgo")
    st.info(
        "Esta pestaña calcula el riesgo como Probabilidad x Consecuencia. "
        "Ayuda a priorizar actuaciones sobre equipos con mayor impacto potencial."
    )
    mostrar_escala("Cómo rellenar riesgo según la matriz SEEIC", ESCALA_RIESGO_TEXTO)

    with st.form("formulario_riesgo"):
        dispositivo = seleccionar_dispositivo(key="riesgo_dispositivo")
        probabilidad = st.selectbox(
            "Probabilidad",
            ["Inusual", "Poco probable", "Posible", "Probable", "Casi segura"],
            index=2,
            help="Según la guía: desde no hay antecedentes o circunstancias excepcionales hasta múltiples ocurrencias o historia creciente de incidentes.",
            key="riesgo_probabilidad"
        )

        consecuencia = st.selectbox(
            "Consecuencia",
            ["Insignificante", "Menor", "Moderada", "Importante", "Extrema"],
            index=2,
            help="Según la guía: desde lesión menor/impacto mínimo hasta muerte inesperada o evento centinela.",
            key="riesgo_consecuencia"
        )

        calcular = st.form_submit_button("Calcular y añadir riesgo")

    if calcular:
        resultado = MATRIZ_RIESGO_SEEIC[consecuencia][probabilidad]
        st.session_state.tabla_riesgo.append({
            "Dispositivo": dispositivo,
            "Probabilidad": probabilidad,
            "Consecuencia": consecuencia,
            "Riesgo": resultado,
            "Estándar_guía_SEEIC": CRITERIO_RIESGO_SEEIC,
            "Descripción_resultado": descripcion_riesgo(resultado),
        })
        st.success("Riesgo añadido correctamente")

    if st.session_state.tabla_riesgo:
        df = pd.DataFrame(st.session_state.tabla_riesgo)
        st.dataframe(df)
        archivo_excel = convertir_a_excel(df, "Riesgo")
        st.download_button("Descargar Excel de riesgo", archivo_excel, "resultado_riesgo.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        boton_descargar_word(df, "Riesgo", "informe_riesgo_SEEIC.docx", "descargar_word_riesgo")
        if st.button("Borrar tabla", key="borrar_riesgo"):
            st.session_state.tabla_riesgo = []
            rerun_app()

# ============================================================
# APP PRINCIPAL
# ============================================================

def main():
    st.sidebar.title("Portal de Electromedicina")
    st.sidebar.write("Selecciona primero la guía general y después la calculadora concreta.")

    guia = st.sidebar.radio(
        "Guía general",
        [
            "Guía de Gestión Estratégica",
            "Guía de Indicadores de Gestión",
        ],
        key="guia_general_principal",
    )

    if guia == "Guía de Gestión Estratégica":
        st.header("Guía de Gestión Estratégica y Responsable del Equipamiento Médico")
        st.caption(
            "Dentro de esta guía están agrupadas las pestañas de cálculo: CCV, IRE, ISET/ISA, "
            "prioridad, idoneidad y riesgo. Solo se renderiza la pestaña seleccionada para evitar "
            "duplicados visuales de etiquetas o ayudas."
        )

        pestaña = st.radio(
            "Pestañas de la Guía de Gestión Estratégica",
            [
                "1. CCV + Vida útil SEEIC",
                "2. Financiación IRE",
                "3. ISET / ISA",
                "4. IPS / IPA / IPI",
                "5. Idoneidad para el propósito",
                "6. Evaluación de riesgo",
            ],
            horizontal=True,
            key="pestana_gestion_estrategica",
        )

        if pestaña == "1. CCV + Vida útil SEEIC":
            pagina_ccv()
        elif pestaña == "2. Financiación IRE":
            pagina_ire()
        elif pestaña == "3. ISET / ISA":
            pagina_iset()
        elif pestaña == "4. IPS / IPA / IPI":
            pagina_prioridad_estrategica()
        elif pestaña == "5. Idoneidad para el propósito":
            pagina_idoneidad()
        elif pestaña == "6. Evaluación de riesgo":
            pagina_riesgo()

    else:
        st.header("Guía de Indicadores de Gestión de los Servicios de Electromedicina")
        st.caption(
            "Esta guía queda separada de la guía estratégica. Aquí se calculan los indicadores "
            "de actividad, mantenimiento, gasto y efectividad."
        )
        pagina_indicadores_gestion()


if __name__ == "__main__":
    main()
