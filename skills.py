import streamlit as st
import requests
import pandas as pd
import time

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    page_title="SimpliRoute Manager",
    page_icon="🚚",
    layout="centered"
)

# --- ESTILOS CSS PERSONALIZADOS ---
st.markdown("""
<style>
    .stButton>button {
        background-color: #2563EB;
        color: white;
        border-radius: 8px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #1D4ED8;
        color: white;
    }
    .stTextArea textarea {
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

# --- TÍTULO ---
st.title("🚚 SimpliRoute Skill Manager")
st.markdown("### Panel para carga masiva de Skills")
st.markdown("---")

# --- BARRA LATERAL (Solo info) ---
with st.sidebar:
    st.header("ℹ️ Información")
    st.info("""
    **Instrucciones:**
    1. Ingresa tu Token.
    2. Escribe o pega la lista de Skills.
    3. Cada línea será un nuevo Skill.
    """)
    st.caption("v2.1 - Case Sensitive")

# --- PANTALLA PRINCIPAL ---

# 1. SECCIÓN DE AUTENTICACIÓN
st.subheader("🔐 1. Autenticación")
token = st.text_input("API Token", type="password", placeholder="Pega tu token de autorización aquí...")

if not token:
    st.warning("⚠️ Ingresa tu Token para poder realizar operaciones.")
else:
    st.success("Token ingresado")

st.markdown("---")

# 2. SECCIÓN DE CREACIÓN MASIVA
st.subheader("📦 2. Carga de Skills (Listado)")

with st.container(border=True):
    with st.form("skill_batch_form", clear_on_submit=False):
        st.write("Ingresa los skills a crear (uno por línea):")
        
        # Área de texto para múltiples entradas
        skills_input = st.text_area(
            "Lista de Skills", 
            height=200, 
            placeholder="Carga_Fragil\nskill_minuscular\nSKILL_MAYUSCULA\n..."
        )
        
        col1, col2 = st.columns([1, 2])
        with col1:
            submitted = st.form_submit_button("🚀 Procesar Lista", use_container_width=True)
        with col2:
            st.caption("Se respetarán mayúsculas y minúsculas tal cual se ingresen.")

        if submitted:
            # Validaciones iniciales
            if not token:
                st.error("❌ Error: Falta el Token de autorización.")
            elif not skills_input.strip():
                st.error("❌ Error: La lista de skills está vacía.")
            else:
                # Preparar lista
                raw_lines = skills_input.split('\n')
                # Limpiar líneas vacías y espacios, PERO SIN .upper() para respetar el formato
                skills_to_process = [line.strip() for line in raw_lines if line.strip()]
                
                total_skills = len(skills_to_process)
                st.info(f"Procesando {total_skills} skills...")
                
                # Configuración de la API
                url = 'https://api.simpliroute.com/v1/routes/skills/'
                headers = {
                    'Content-Type': 'application/json',
                    'Authorization': f'Token {token}'
                }

                # Barra de progreso
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                results_log = []
                success_count = 0
                error_count = 0

                # Bucle de procesamiento
                for i, skill_name in enumerate(skills_to_process):
                    # Actualizar UI
                    status_text.text(f"Enviando ({i+1}/{total_skills}): {skill_name}...")
                    progress_bar.progress((i + 1) / total_skills)
                    
                    # Preparar resultado individual
                    log_entry = {
                        "Skill": skill_name,
                        "Estado": "",
                        "Código": 0,
                        "Detalle": ""
                    }

                    try:
                        payload = {"skill": skill_name}
                        response = requests.post(url, headers=headers, json=payload)
                        
                        log_entry["Código"] = response.status_code
                        
                        if response.ok:
                            success_count += 1
                            log_entry["Estado"] = "✅ Éxito"
                            log_entry["Detalle"] = "Creado correctamente"
                        else:
                            error_count += 1
                            log_entry["Estado"] = "❌ Error"
                            try:
                                resp_json = response.json()
                                # Intentar obtener mensaje de error legible
                                log_entry["Detalle"] = str(resp_json.get('detail') or resp_json)
                            except:
                                log_entry["Detalle"] = response.text[:50] # Primeros 50 caracteres
                                
                    except Exception as e:
                        error_count += 1
                        log_entry["Estado"] = "⚠️ Fallo Red"
                        log_entry["Detalle"] = str(e)
                    
                    results_log.append(log_entry)
                    # Pequeña pausa para no saturar la API (opcional)
                    time.sleep(0.1)

                # Finalización
                status_text.empty()
                progress_bar.empty()
                
                # Resumen
                if error_count == 0:
                    st.success(f"✅ Proceso terminado: {success_count} creados exitosamente.")
                else:
                    st.warning(f"⚠️ Proceso terminado con observaciones: {success_count} creados, {error_count} fallidos.")
                
                # Mostrar Tabla de Resultados
                df_results = pd.DataFrame(results_log)
                st.dataframe(
                    df_results, 
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Estado": st.column_config.TextColumn("Estado", width="small"),
                        "Código": st.column_config.NumberColumn("HTTP", format="%d", width="small"),
                    }
                )