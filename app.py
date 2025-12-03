import streamlit as st
import pandas as pd
from fpdf import FPDF
from datetime import date
import base64
import ssl

# --- HACK PARA MAC: Desactivar verificación SSL ---
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context
# --------------------------------------------------

# --- Configuración de la clase PDF (DISEÑO MEJORADO) ---
class PDF(FPDF):
    def header(self):
        # 1. LOGO: Busca el archivo 'logo.png'
        try:
            # x=10, y=8, w=25 (ajusta w para cambiar el tamaño)
            self.image('logo.png', 10, 8, 25) 
        except:
            pass # Si no hay logo, no hace nada

        # 2. TÍTULO Y DATOS
        self.set_font('helvetica', 'B', 20)
        self.cell(80) # Mover a la derecha para dejar espacio al logo
        self.cell(30, 10, 'COTIZACIÓN', 0, 1, 'C')
        
        # Datos de contacto
        self.set_font('helvetica', '', 9)
        self.cell(80)
        self.cell(30, 5, 'On The Rocks | Mobile Bar', 0, 1, 'C')
        self.cell(80)
        self.cell(30, 5, 'info@ontherocksla.com | Tel: 5970-2258', 0, 1, 'C')
        
        # Línea azul separadora
        self.set_draw_color(0, 80, 180)
        self.set_line_width(1)
        self.line(10, 35, 200, 35)
        self.ln(20)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(128)
        self.cell(0, 10, f'Página {self.page_no()} - Cotización generada por Sistema Web | Todos los derechos reservados', 0, 0, 'C')

# --- Función para generar el PDF ---
def generar_pdf(nombre, lista_items):
    # AQUI ESTABA EL ERROR: Primero creamos el objeto pdf
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    
    # Datos del Cliente
    pdf.set_text_color(0, 0, 0) # Negro
    pdf.cell(200, 10, txt=f"Cliente: {nombre}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(200, 10, txt=f"Fecha: {date.today()}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10) 
    
    # --- ENCABEZADOS DE TABLA CON COLOR ---
    pdf.set_fill_color(200, 220, 255) # Azul claro de fondo
    pdf.set_draw_color(0, 0, 0) # Borde negro
    pdf.set_font("helvetica", 'B', 12)
    
    # fill=True activa el color de fondo
    pdf.cell(80, 10, "Descripción", border=1, fill=True)
    pdf.cell(30, 10, "Cant.", border=1, fill=True) # Abrevié Cantidad
    pdf.cell(40, 10, "Precio", border=1, fill=True)
    pdf.cell(40, 10, "Total", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    
    # --- FILAS DE PRODUCTOS ---
    pdf.set_font("helvetica", size=12)
    grand_total = 0
    
    for item in lista_items:
        nombre_prod, cant, precio = item
        total = cant * precio
        grand_total += total
        
        pdf.cell(80, 10, nombre_prod, border=1)
        pdf.cell(30, 10, str(cant), border=1)
        pdf.cell(40, 10, f"Q{precio:.2f}", border=1)
        pdf.cell(40, 10, f"Q{total:.2f}", border=1, new_x="LMARGIN", new_y="NEXT")
        
    # --- TOTAL FINAL ---
    pdf.ln(5)
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(150, 10, "Total a Pagar:", border=0, align='R')
    pdf.set_fill_color(255, 255, 200) # Amarillo suave para el total
    pdf.cell(40, 10, f"Q{grand_total:.2f}", border=1, new_x="LMARGIN", new_y="NEXT", align='C', fill=True)
    
    return bytes(pdf.output())

# --- INTERFAZ WEB (Streamlit) ---
st.set_page_config(page_title="Cotizador PRO", layout="centered", page_icon="💼")
st.title("💼 Cotizador Profesional")

if 'productos' not in st.session_state:
    st.session_state.productos = []

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("Datos de Entrada")
    nombre_cliente = st.text_input("Nombre Cliente")
    st.divider()
    
    # URL de Google Sheets
    url_datos = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRjzEZKV9zM_WrNMaywSn9BLc3JiaeDJcAt0UjmcNHecUCGzGhjV3_wDCgYm-AUvyd3fMcKVwsRHK6g/pub?output=csv"

    @st.cache_data(ttl=60) # Actualiza cada 60 segundos
    def cargar_datos():
        return pd.read_csv(url_datos)

    try:
        df_productos = cargar_datos()
        lista_nombres = df_productos['Producto'].tolist()
    except Exception as e:
        st.error(f"⚠️ Error de conexión: {e}") 
        df_productos = pd.DataFrame() 
        lista_nombres = []

    st.subheader("Agregar Item")
    prod = st.selectbox("Producto", lista_nombres)

    precio_sugerido = 0.0
    if not df_productos.empty and prod:
        fila = df_productos[df_productos['Producto'] == prod]
        if not fila.empty:
            precio_sugerido = float(fila.iloc[0]['Precio'])

    cant = st.number_input("Cantidad", 1, 100)
    prec = st.number_input("Precio", 0.0, 10000.0, value=precio_sugerido)
    
    if st.button("Agregar a la Lista"):
        st.session_state.productos.append((prod, cant, prec))
        st.success("Agregado")

# --- ÁREA PRINCIPAL ---
st.subheader("Vista Previa")

if st.session_state.productos:
    # Tabla bonita en la web
    df_mostrar = pd.DataFrame(st.session_state.productos, columns=["Producto", "Cantidad", "Precio"])
    st.dataframe(df_mostrar, use_container_width=True)
    
    col_borrar, col_espacio = st.columns([1, 4])
    with col_borrar:
        if st.button("🗑️ Borrar Todo"):
            st.session_state.productos = []
            st.rerun()

    st.divider()

    if st.button("📄 Generar Cotización PDF", type="primary"):
        if nombre_cliente:
            try:
                pdf_bytes = generar_pdf(nombre_cliente, st.session_state.productos)
                
                # Visualizador
                base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
                pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600" type="application/pdf"></iframe>'
                
                st.markdown("### Documento Final")
                st.markdown(pdf_display, unsafe_allow_html=True)
                
                st.download_button(
                    label="⬇️ Descargar PDF",
                    data=pdf_bytes,
                    file_name=f"Cotizacion_{nombre_cliente}.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error generando PDF: {e}")
        else:
            st.warning("⚠️ ¡Falta el nombre del cliente!")
else:
    st.info("👈 Agrega productos desde el menú lateral.")