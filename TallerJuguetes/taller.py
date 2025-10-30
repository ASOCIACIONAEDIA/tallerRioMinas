import os
import io
import requests
from PIL import Image
import streamlit as st


# Config
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
TITLE = "Taller de Juguetes Mágicos"
SUBTITLE = "Convierte el dibujo de un niño en un juguete de verdad"
OUTPUT_DIR = os.path.join("TallerJuguetes", "outputs")
HAPPY_GIF = os.path.join("TallerJuguetes", "assets", "happy-robot.gif")


def themed_header():
    st.set_page_config(page_title=TITLE, page_icon="🧸", layout="centered")
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Bubblegum+Sans&display=swap');
        
        html, body, [class^="css"] {
            font-family: 'Fredoka', 'Comic Sans MS', cursive !important;
        }
        
        .stApp {
            background: linear-gradient(135deg, #FFE5EC 0%, #FFF0F5 25%, #E7F3FF 50%, #FFF5E1 75%, #F0E7FF 100%);
        }
        
        /* Hero Section */
        .hero {
            background: white;
            border-radius: 30px;
            padding: 30px;
            margin: 20px 0 30px 0;
            border: 5px solid #FF6B9D;
            box-shadow: 0 10px 30px rgba(255, 107, 157, 0.2);
            text-align: center;
        }
        
        .title {
            font-family: 'Bubblegum Sans', cursive;
            font-size: 3rem;
            color: #FF6B9D;
            text-shadow: 3px 3px 0px #FFD93D;
            margin-bottom: 10px;
        }
        
        .subtitle {
            font-size: 1.3rem;
            color: #7B68EE;
            font-weight: 600;
            margin-bottom: 15px;
        }
        
        .badge {
            display: inline-block;
            background: linear-gradient(135deg, #FFD93D, #FFB347);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 700;
            margin: 5px;
            font-size: 0.9rem;
            box-shadow: 0 3px 10px rgba(255, 179, 71, 0.3);
        }
        
        /* Cards */
        .card {
            background: white;
            border: 4px solid #6BCF7F;
            border-radius: 25px;
            padding: 20px;
            margin: 15px 0;
            box-shadow: 0 5px 20px rgba(107, 207, 127, 0.2);
        }
        
        .card b {
            color: #6BCF7F;
            font-size: 1.2rem;
        }
        
        .cardAccent {
            background: linear-gradient(135deg, #FFF 0%, #FFE5EC 100%);
            border: 4px dashed #FF6B9D;
            border-radius: 25px;
            padding: 20px;
            box-shadow: 0 5px 20px rgba(255, 107, 157, 0.15);
        }
        
        .uploadedFile {
            border: 4px dashed #7B68EE;
            border-radius: 25px;
            padding: 20px;
            background: linear-gradient(135deg, #FFF 0%, #E7F3FF 100%);
            text-align: center;
            font-size: 1.2rem;
            font-weight: 700;
            color: #7B68EE;
            margin-bottom: 15px;
        }
        
        /* Buttons */
        .stButton > button {
            width: 100%;
            background: linear-gradient(135deg, #FFD93D 0%, #FF6B9D 100%);
            color: white;
            font-family: 'Fredoka', cursive;
            font-size: 1.2rem;
            font-weight: 700;
            border: none;
            border-radius: 50px;
            padding: 15px 30px;
            box-shadow: 0 5px 15px rgba(255, 107, 157, 0.4);
            transition: all 0.3s ease;
            text-transform: uppercase;
        }
        
        .stButton > button:hover {
            background: linear-gradient(135deg, #FF6B9D 0%, #FFD93D 100%);
            transform: scale(1.05);
            box-shadow: 0 8px 20px rgba(255, 107, 157, 0.6);
        }
        
        .stButton > button:disabled {
            background: #ddd;
            color: #999;
            cursor: not-allowed;
        }
        
        /* Download button special style */
        .stDownloadButton > button {
            background: linear-gradient(135deg, #6BCF7F 0%, #4ECDC4 100%);
        }
        
        .stDownloadButton > button:hover {
            background: linear-gradient(135deg, #4ECDC4 0%, #6BCF7F 100%);
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: transparent;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: white;
            border-radius: 20px 20px 0 0;
            padding: 15px 25px;
            font-size: 1.2rem;
            font-weight: 700;
            border: 3px solid #E0BBE4;
            color: #7B68EE;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #E0BBE4, #D4A5D4);
            color: white;
        }
        
        /* Input fields */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            border: 3px solid #E0BBE4;
            border-radius: 15px;
            padding: 12px;
            font-size: 1rem;
            font-family: 'Fredoka', cursive;
        }
        
        .stSelectbox > div > div > div {
            border: 3px solid #E0BBE4;
            border-radius: 15px;
        }
        
        /* File uploader */
        .stFileUploader > div {
            border: 4px dashed #7B68EE;
            border-radius: 25px;
            padding: 20px;
            background: white;
        }
        
        /* Modal overlay */
        .overlay {
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.6);
            z-index: 9999;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .overlayBox {
            background: white;
            border-radius: 30px;
            padding: 40px;
            border: 5px solid #FFD93D;
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
            text-align: center;
        }
        
        .loader {
            width: 80px;
            height: 80px;
            border: 8px solid #FFE5EC;
            border-top-color: #FF6B9D;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px auto;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .overlayBox div:last-child {
            font-size: 1.4rem;
            font-weight: 800;
            color: #FF6B9D;
            font-family: 'Bubblegum Sans', cursive;
        }
        
        /* Footer */
        .footer {
            text-align: center;
            color: #7B68EE;
            font-size: 1rem;
            font-weight: 600;
            margin-top: 40px;
            padding: 20px;
            background: white;
            border-radius: 20px;
            border: 3px solid #E0BBE4;
        }
        
        /* Hide Streamlit elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        .block-container {
            padding-top: 2rem !important;
            max-width: 900px !important;
        }
        
        /* Image styling */
        .stImage {
            border-radius: 20px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class='hero'>
          <div class='title'>✨ {TITLE} ✨</div>
          <div class='subtitle'>🎨 {SUBTITLE} 🧸</div>
          <div>
            <span class='badge'>🤖 IA para niños</span>
            <span class='badge'>🎨 Aprende creando</span>
            <span class='badge'>🛡️ Seguro y divertido</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def call_backend(image_bytes: bytes, filename: str, content_type: str, prompt: str | None = None, aspect_ratio: str | None = None) -> bytes:
    url = f"{BACKEND_URL}/api/transform"
    files = {
        "file": (filename, io.BytesIO(image_bytes), content_type or "image/png"),
    }
    data = {}
    if prompt:
        data["prompt"] = prompt
    if aspect_ratio:
        data["aspect_ratio"] = aspect_ratio
    resp = requests.post(url, files=files, data=data, timeout=120)
    if resp.status_code != 200:
        raise RuntimeError(f"Error del servidor: {resp.status_code} - {resp.text}")
    ct = resp.headers.get("Content-Type", "")
    if not ct.startswith("image/"):
        raise RuntimeError(f"Respuesta no es imagen (Content-Type={ct}): {resp.text[:500]}")
    return resp.content


def ensure_dirs():
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    except Exception:
        pass


def show_modal(message: str, gif_path: str | None = None):
    holder = st.empty()
    html = [
        "<div class='overlay'>",
        "  <div class='overlayBox'>",
    ]
    if gif_path and os.path.exists(gif_path):
        try:
            with open(gif_path, "rb") as fp:
                import base64
                b64 = base64.b64encode(fp.read()).decode()
                html.append(f"<img src='data:image/gif;base64,{b64}' style='width:150px;height:150px;border-radius:20px;display:block;margin:0 auto 15px auto' />")
        except Exception:
            html.append("<div class='loader'></div>")
    else:
        html.append("<div class='loader'></div>")
    html.append(f"<div>{message}</div>")
    html.append("  </div>")
    html.append("</div>")
    holder.markdown("\n".join(html), unsafe_allow_html=True)
    return holder


def main():
    themed_header()
    ensure_dirs()
    
    st.markdown(
        """
        <div class='card'>
        <b>¿Cómo funciona? 🚀</b><br/><br/>
        📝 <b>Paso 1:</b> Sube un dibujo infantil<br/>
        🤖 <b>Paso 2:</b> Nuestro robot mágico lo entiende<br/>
        ✨ <b>Paso 3:</b> ¡Lo transforma en un juguete realista!
        </div>
        """.strip(),
        unsafe_allow_html=True,
    )

    tabs = st.tabs(["🖍️ Sube tu dibujo", "🧸 Resultado Mágico"])

    with tabs[0]:
        uploaded = st.file_uploader("📤 Sube tu dibujo aquí (PNG/JPG)", type=["png", "jpg", "jpeg"], label_visibility="visible")

    if "generated_bytes" not in st.session_state:
        st.session_state.generated_bytes = None
    if "generated_mime" not in st.session_state:
        st.session_state.generated_mime = "image/png"
    if "suggested_name" not in st.session_state:
        st.session_state.suggested_name = "juguete_realista.png"

    col1, col2 = st.columns(2)
    
    with col1:
        if uploaded is not None:
            st.markdown("<div class='uploadedFile'>🎨 ¡Dibujo subido con éxito!</div>", unsafe_allow_html=True)
            st.image(uploaded, caption="Tu dibujo original", use_container_width=True)

    if uploaded is not None:
        base_name, _ = os.path.splitext(uploaded.name)
        default_out = f"{base_name}-juguete.png"
        st.session_state.suggested_name = st.text_input("💾 Nombre para tu juguete", value=st.session_state.suggested_name or default_out)

        if st.button("✨ ¡CONVERTIR EN JUGUETE REAL!", use_container_width=True):
            overlay = show_modal("🪄 Haciendo magia... ✨", gif_path=HAPPY_GIF)
            try:
                image_bytes = uploaded.read()
                generated_bytes = call_backend(
                    image_bytes=image_bytes,
                    filename=uploaded.name,
                    content_type=uploaded.type,
                )
                st.session_state.generated_bytes = generated_bytes
                st.session_state.generated_mime = "image/png"
            except Exception as e:
                st.error("😢 Algo salió mal. Revisa que el backend esté corriendo y tu clave esté configurada.")
                st.caption(str(e))
            finally:
                overlay.empty()
            try:
                st.balloons()
            except Exception:
                pass

    with col2:
        if st.session_state.generated_bytes:
            try:
                Image.open(io.BytesIO(st.session_state.generated_bytes)).verify()
                st.markdown("<div class='cardAccent'>", unsafe_allow_html=True)
                st.image(st.session_state.generated_bytes, caption="¡Tu juguete mágico! 🎉", use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                user_edit = st.text_area("🎨 ¿Quieres cambiar algo? Escribe tu idea aquí (ej: \"hazlo de color azul pastel\")", height=100)
                aspect = st.selectbox("📐 Relación de aspecto (opcional)", ["Auto", "1:1", "16:9", "9:16", "3:2", "2:3"], index=0)
                aspect_value = None if aspect == "Auto" else aspect
                
                if st.button("🔁 APLICAR CAMBIOS MÁGICOS", use_container_width=True, disabled=not user_edit.strip()):
                    try:
                        overlay2 = show_modal("🎨 Editando tu juguete... ✨", gif_path=HAPPY_GIF)
                        edited_bytes = call_backend(
                            image_bytes=st.session_state.generated_bytes,
                            filename="edicion.png",
                            content_type="image/png",
                            prompt=user_edit.strip(),
                            aspect_ratio=aspect_value,
                        )
                        st.session_state.generated_bytes = edited_bytes
                        overlay2.empty()
                        st.rerun()
                    except Exception as e:
                        st.error("😢 No se pudo aplicar la edición.")
                        st.caption(str(e))
                
                file_name = st.session_state.suggested_name or "juguete_realista.png"
                st.download_button(
                    label="⬇️ DESCARGAR MI JUGUETE",
                    data=st.session_state.generated_bytes,
                    file_name=file_name,
                    mime=st.session_state.generated_mime,
                    use_container_width=True,
                )
                
                try:
                    output_path = os.path.join(OUTPUT_DIR, file_name)
                    with open(output_path, "wb") as f:
                        f.write(st.session_state.generated_bytes)
                except Exception:
                    pass
            except Exception as e:
                st.error("❌ La respuesta no es una imagen válida.")
                st.code(str(e))

    st.markdown(
        "<div class='footer'>🌟 Creado con ❤️ por AEDIA • Talleres IA 🚀</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()