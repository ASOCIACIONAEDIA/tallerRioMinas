import os
import base64
import io
from PIL import Image
import random
import streamlit as st
try:
    from TallerJuguetes import taller as taller_app
    from TallerJuguetes import voice_chat as voice_app
except Exception:
    import importlib
    taller_app = importlib.import_module("taller")
    voice_app = importlib.import_module("voice_chat")


st.set_page_config(page_title="AEDIA - Talleres IA", page_icon="🤖", layout="centered")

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
    
    /* Contenedor principal */
    .main-container {
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
    }
    
    /* Título principal */
    .main-title {
        font-family: 'Bubblegum Sans', cursive;
        font-size: 3.5rem;
        color: #FF6B9D;
        text-align: center;
        text-shadow: 4px 4px 0px #FFD93D, 
                     6px 6px 0px #6BCF7F,
                     8px 8px 0px #4ECDC4;
        margin: 30px 0 10px 0;
        animation: bounce 2s infinite;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.3rem;
        color: #7B68EE;
        font-weight: 600;
        margin-bottom: 40px;
    }
    
    /* Grid de tarjetas */
    .cards-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 30px;
        margin-top: 30px;
    }
    
    /* Tarjetas de talleres */
    .workshop-card {
        background: white;
        border-radius: 30px;
        padding: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        border: 5px solid;
        position: relative;
        overflow: hidden;
    }
    
    .workshop-card:hover {
        transform: translateY(-10px) rotate(1deg);
        box-shadow: 0 15px 40px rgba(0,0,0,0.25);
    }
    
    .card-toys {
        border-color: #FF6B9D;
        background: linear-gradient(135deg, #FFF 0%, #FFE5EC 100%);
    }
    
    .card-stories {
        border-color: #7B68EE;
        background: linear-gradient(135deg, #FFF 0%, #E7F3FF 100%);
    }
    
    .card-icon {
        font-size: 4rem;
        text-align: center;
        margin-bottom: 15px;
        filter: drop-shadow(3px 3px 5px rgba(0,0,0,0.2));
    }
    
    .card-title {
        font-family: 'Bubblegum Sans', cursive;
        font-size: 2rem;
        text-align: center;
        margin: 15px 0;
        color: #333;
    }
    
    .card-description {
        text-align: center;
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 20px;
        line-height: 1.5;
    }
    
    /* Botones */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #FFD93D 0%, #FF6B9D 100%);
        color: white;
        font-family: 'Fredoka', cursive;
        font-size: 1.3rem;
        font-weight: 700;
        border: none;
        border-radius: 50px;
        padding: 15px 30px;
        box-shadow: 0 5px 15px rgba(255, 107, 157, 0.4);
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #FF6B9D 0%, #FFD93D 100%);
        transform: scale(1.05);
        box-shadow: 0 8px 20px rgba(255, 107, 157, 0.6);
    }
    
    /* Botón de volver */
    .back-button button {
        background: linear-gradient(135deg, #6BCF7F 0%, #4ECDC4 100%);
        font-size: 1rem;
        padding: 10px 20px;
    }
    
    /* Decoraciones flotantes */
    .decoration {
        position: fixed;
        opacity: 0.15;
        pointer-events: none;
        z-index: -1;
    }
    
    /* Ocultar elementos de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Espaciado */
    .block-container {
        padding-top: 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

ASSETS = {
    "robot": os.path.join("TallerJuguetes", "assets", "happy-robot.gif"),
}
ASSET_IMAGES = [
    os.path.join("TallerJuguetes", "assets", "juguete_realista.png"),
    os.path.join("TallerJuguetes", "assets", "juguete_realista_juan.png"),
    os.path.join("TallerJuguetes", "assets", "juguetes-a-medida-wendy-tao-25.jpg"),
    os.path.join("TallerJuguetes", "assets", "pepe_perez.png"),
    os.path.join("TallerJuguetes", "assets", "pepeperoz.png"),
]

def b64_img(path: str | None, max_width: int = 600) -> tuple[str,str] | None:
    if not path or not os.path.exists(path):
        return None
    try:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".gif":
            with open(path, "rb") as fp:
                data = base64.b64encode(fp.read()).decode()
            return data, "image/gif"
        img = Image.open(path).convert("RGBA" if ext == ".png" else "RGB")
        w, h = img.size
        if w > max_width:
            new_h = int(h * (max_width / float(w)))
            img = img.resize((max_width, new_h))
        buf = io.BytesIO()
        if ext in [".jpg", ".jpeg"]:
            img.save(buf, format="JPEG", quality=70, optimize=True)
            mime = "image/jpeg"
        else:
            img.save(buf, format="PNG", optimize=True)
            mime = "image/png"
        data = base64.b64encode(buf.getvalue()).decode()
        return data, mime
    except Exception:
        return None

def paint_background():
    imgs = [b64_img(p, max_width=400) for p in ASSET_IMAGES]
    imgs = [i for i in imgs if i]
    
    if imgs:
        decorations = ""
        random.seed(42)
        positions = [
            (5, 10, 200), (85, 15, 180), (10, 70, 220),
            (80, 75, 200), (45, 85, 250), (25, 40, 190)
        ]
        
        for idx, tup in enumerate(imgs[:6] if len(imgs) >= 6 else imgs):
            data, mime = tup
            if idx < len(positions):
                x, y, size = positions[idx]
                decorations += f"""
                <div class="decoration" style="left:{x}%; top:{y}%; width:{size}px;">
                    <img src="data:{mime};base64,{data}" 
                         style="width:100%; border-radius:20px; filter: blur(3px) brightness(1.1);" />
                </div>
                """
        
        st.markdown(decorations, unsafe_allow_html=True)

paint_background()

def topbar():
    if st.session_state.get("page", "home") != "home":
        col1, col2, col3 = st.columns([2, 6, 2])
        with col1:
            st.markdown("<div class='back-button'>", unsafe_allow_html=True)
            if st.button("⬅️ Volver", use_container_width=True):
                st.session_state.page = "home"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

def render_home():
    topbar()
    
    st.markdown("""
        <div class="main-container">
            <div class="main-title">✨ Talleres de IA ✨</div>
            <div class="subtitle">🎨 ¡Elige tu aventura creativa! 🚀</div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='cards-grid'>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div class="workshop-card card-toys">
                <div class="card-icon">🧸</div>
                <div class="card-title">Taller de Juguetes</div>
                <div class="card-description">
                    ¡Convierte tus dibujos en juguetes de verdad!
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("¡CREAR JUGUETES!", key="go_juguetes", use_container_width=True):
            st.session_state.page = "taller"
            st.rerun()
    
    with col2:
        st.markdown("""
            <div class="workshop-card card-stories">
                <div class="card-icon">📖</div>
                <div class="card-title">Cuentacuentos</div>
                <div class="card-description">
                    Crea historias mágicas con ilustraciones
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Cuentacuentos 🌟", key="go_cuentos", use_container_width=True):
            st.session_state.page = "cuento"
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

def render_taller():
    topbar()
    taller_app.main()

def render_cuento():
    topbar()
    voice_app.main()

page = st.session_state.get("page", "home")
if page == "home":
    render_home()
elif page == "taller":
    render_taller()
elif page == "cuento":
    render_cuento()
else:
    render_home()