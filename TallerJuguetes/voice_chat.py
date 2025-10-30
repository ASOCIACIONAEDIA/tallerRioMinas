import os
import streamlit as st
import streamlit.components.v1 as components

TITLE = "Lorita Catalina la cuentacuentos"
SUBTITLE = "¡Creamos tu cuento con IA y Lorita Catalina te lo cuenta!"
PARROT_GIF = os.path.join("TallerJuguetes", "assets", "parrot.gif")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def themed_header():
    st.set_page_config(page_title=TITLE, page_icon="🦜", layout="centered")
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Bubblegum+Sans&display=swap');
        
        html, body, [class^="css"] {
            font-family: 'Fredoka', 'Comic Sans MS', cursive !important;
        }
        
        .stApp {
            background: linear-gradient(135deg, #FFF5E1 0%, #FFE5EC 25%, #E7F3FF 50%, #F0E7FF 100%);
        }
        
        /* Hero Section */
        .hero {
            background: white;
            border-radius: 30px;
            padding: 30px;
            margin: 20px 0 30px 0;
            border: 5px solid #FFD93D;
            box-shadow: 0 10px 30px rgba(255, 217, 61, 0.3);
            text-align: center;
        }
        
        .title {
            font-family: 'Bubblegum Sans', cursive;
            font-size: 3rem;
            color: #FFD93D;
            text-shadow: 3px 3px 0px #FF6B9D;
            margin-bottom: 10px;
        }
        
        .subtitle {
            font-size: 1.3rem;
            color: #7B68EE;
            font-weight: 600;
            margin-bottom: 15px;
        }
        
        /* Voice Container */
        .voice-container {
            background: linear-gradient(135deg, #FFE5EC, #FFF0F5);
            border: 5px solid #FF6B9D;
            border-radius: 30px;
            padding: 30px;
            margin: 20px 0;
            box-shadow: 0 10px 30px rgba(255, 107, 157, 0.3);
            text-align: center;
            position: relative;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        
        .gif-container {
            width: 400px;
            height: 400px;
            max-width: 90%;
            margin: 0 auto 20px auto;
            border-radius: 30px;
            overflow: hidden;
            border: 5px solid #FFD93D;
            box-shadow: 0 8px 25px rgba(255, 217, 61, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            background: white;
            position: relative;
            box-sizing: border-box;
        }
        
        .gif-container img {
            width: 100%;
            height: 100%;
            object-fit: contain;
            display: block;
        }
        
        .status-indicator {
            display: inline-block;
            padding: 12px 24px;
            border-radius: 20px;
            font-size: 1.2rem;
            font-weight: 700;
            margin: 15px 0;
        }
        
        .status-idle {
            background: #E0E0E0;
            color: #666;
        }
        
        .status-listening {
            background: linear-gradient(135deg, #6BCF7F, #4ECDC4);
            color: white;
            animation: pulse 1.5s infinite;
        }
        
        .status-speaking {
            background: linear-gradient(135deg, #FFD93D, #FFB347);
            color: white;
            animation: pulse 1.5s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.05); opacity: 0.8; }
        }
        
        /* Controls */
        .controls-container {
            display: flex;
            gap: 15px;
            justify-content: center;
            flex-wrap: wrap;
            margin-top: 20px;
        }
        
        .control-button {
            background: linear-gradient(135deg, #6BCF7F, #4ECDC4);
            color: white;
            border: none;
            border-radius: 50px;
            padding: 15px 30px;
            font-size: 1.2rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 5px 15px rgba(107, 207, 127, 0.4);
        }
        
        .control-button:hover {
            transform: scale(1.05);
            box-shadow: 0 8px 20px rgba(107, 207, 127, 0.6);
        }
        
        .control-button.stop {
            background: linear-gradient(135deg, #FF6B9D, #FF8FAB);
        }
        
        .control-button:disabled {
            background: #ddd;
            color: #999;
            cursor: not-allowed;
        }
        
        /* Info card */
        .info-card {
            background: white;
            border: 4px solid #E0BBE4;
            border-radius: 25px;
            padding: 20px;
            margin: 20px 0;
        }
        
        .info-card h3 {
            color: #7B68EE;
            font-family: 'Bubblegum Sans', cursive;
            font-size: 1.5rem;
            margin-bottom: 10px;
        }
        
        .info-card ul {
            text-align: left;
            color: #666;
            font-size: 1rem;
            line-height: 1.8;
        }
        
        .block-container {
            max-width: 900px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    
    st.markdown(
        f"""
        <div class='hero'>
          <div class='title'>🦜 {TITLE} 🦜</div>
          <div class='subtitle'>🎤 {SUBTITLE} 🔊</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_parrot_b64():
    """Get base64 encoded parrot gif"""
    if not os.path.exists(PARROT_GIF):
        return None
    try:
        import base64
        with open(PARROT_GIF, "rb") as fp:
            return base64.b64encode(fp.read()).decode()
    except Exception:
        return None


def main():
    themed_header()
    
    # Initialize session state
    if "voice_status" not in st.session_state:
        st.session_state.voice_status = "idle"  # idle, listening, speaking
    if "webrtc_ready" not in st.session_state:
        st.session_state.webrtc_ready = False
    if "call_id" not in st.session_state:
        st.session_state.call_id = None
    
    # Get parrot gif
    parrot_b64 = get_parrot_b64()
    
    st.markdown("<div class='voice-container'>", unsafe_allow_html=True)
    
    # GIF Display - todo en un solo bloque HTML para evitar que Streamlit lo separe
    gif_html = ""
    if parrot_b64:
        gif_html = f"<img src='data:image/gif;base64,{parrot_b64}' alt='Loro parlante' style='width:100%;height:100%;object-fit:contain;' />"
    else:
        gif_html = "<div style='font-size:8rem;display:flex;align-items:center;justify-content:center;height:100%;'>🦜</div>"
    
    st.markdown(
        f"""
        <div class='gif-container'>
            {gif_html}
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Status indicator
    status_class = f"status-{st.session_state.voice_status}"
    status_text = {
        "idle": "⚪ Esperando...",
        "listening": "🎤 ¡Te estoy escuchando!",
        "speaking": "🔊 ¡Estoy hablando!"
    }.get(st.session_state.voice_status, "⚪ Esperando...")
    
    st.markdown(
        f"<div class='status-indicator {status_class}'>{status_text}</div>",
        unsafe_allow_html=True
    )
    
    # Controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_btn = st.button("🎤 EMPEZAR A HABLAR", use_container_width=True, disabled=st.session_state.voice_status != "idle")
        if start_btn:
            st.session_state.voice_status = "listening"
            st.rerun()
    
    with col2:
        stop_btn = st.button("🛑 DETENER", use_container_width=True, disabled=st.session_state.voice_status == "idle")
        if stop_btn:
            st.session_state.voice_status = "idle"
            st.rerun()
    
    with col3:
        reset_btn = st.button("🔄 REINICIAR", use_container_width=True)
        if reset_btn:
            st.session_state.voice_status = "idle"
            st.session_state.call_id = None
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Info card
    st.markdown("""
        <div class='info-card'>
            <h3>¿Cómo funciona? 🚀</h3>
            <ul>
                <li>🎤 <b>Pulsa "Empezar a hablar"</b> y permite el acceso al micrófono</li>
                <li>💬 <b>Habla con normalidad</b> - Lorita Catalina te escuchará y responderá</li>
                <li>🦜 <b>Observa a la lorita</b> - te indica cuando está escuchando o hablando</li>
                <li>🛑 <b>Pulsa "Detener"</b> cuando quieras parar la conversación</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    # WebRTC Component - Real implementation using OpenAI Realtime API WebSocket
    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <script src="https://cdn.jsdelivr.net/npm/openai@latest/dist/index.browser.js"></script>
        </head>
        <body>
            <script>
                // Wait for OpenAI SDK to load
                let sdkLoaded = false;
                const checkSDK = setInterval(() => {{
                    if (window.OpenAI || (window.openai && window.openai.Realtime)) {{
                        sdkLoaded = true;
                        clearInterval(checkSDK);
                        console.log("OpenAI SDK loaded");
                    }}
                }}, 100);
                
                setTimeout(() => {{
                    if (!sdkLoaded) {{
                        clearInterval(checkSDK);
                        console.warn("OpenAI SDK not loaded, using raw WebSocket");
                    }}
                }}, 5000);
            </script>
            <script>
                const BACKEND_URL = "{BACKEND_URL}";
                let ws = null;
                let localStream = null;
                let audioContext = null;
                let isConnected = false;
                let currentStatus = "{st.session_state.voice_status}";
                let audioQueue = [];
                let isPlaying = false;
                let nextPlayTime = 0;
                
                function updateStatus(status) {{
                    currentStatus = status;
                    if (window.parent) {{
                        window.parent.postMessage({{
                            type: "status_update",
                            status: status
                        }}, "*");
                    }}
                }}
                
                async function startVoiceChat() {{
                    try {{
                        updateStatus("listening");
                        
                        // Reset audio playback state
                        audioQueue = [];
                        isPlaying = false;
                        nextPlayTime = 0;
                        
                        console.log("Connecting to backend WebSocket proxy...");
                        
                        // Connect to backend WebSocket proxy
                        // The backend will add the required Authorization and OpenAI-Beta headers
                        const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
                        const backendHost = BACKEND_URL.replace("http://", "").replace("https://", "");
                        const wsUrl = `${{wsProtocol}}//${{backendHost}}/api/realtime/ws`;
                        
                        console.log("WebSocket URL:", wsUrl);
                        ws = new WebSocket(wsUrl);
                        
                        let sessionReady = false;
                        
                        // WebSocket handlers
                        ws.onopen = () => {{
                            console.log("WebSocket proxy connected");
                            isConnected = true;
                        }};
                        
                        ws.onmessage = (event) => {{
                            try {{
                                const msg = JSON.parse(event.data);
                                console.log("WS message:", msg.type);
                                
                                if (msg.type === "session.created") {{
                                    sessionReady = true;
                                    console.log("Session ready:", msg.session?.id);
                                }}
                                
                                handleServerEvent(msg);
                            }} catch (e) {{
                                console.error("Error parsing message:", e, event.data);
                            }}
                        }};
                        
                        ws.onerror = (error) => {{
                            console.error("WebSocket error:", error);
                            updateStatus("idle");
                            alert("Error de conexión WebSocket. Revisa la consola.");
                        }};
                        
                        ws.onclose = (event) => {{
                            console.log("WebSocket closed", event.code, event.reason);
                            isConnected = false;
                            sessionReady = false;
                            updateStatus("idle");
                            if (event.code !== 1000 && event.code !== 1001) {{
                                alert(`Conexión cerrada: ${{event.code}} ${{event.reason || "Sin razón"}}`);
                            }}
                        }};
                        
                        // Wait for session to be ready before starting audio
                        await new Promise((resolve, reject) => {{
                            const timeout = setTimeout(() => {{
                                if (!sessionReady) {{
                                    reject(new Error("Timeout waiting for session"));
                                }}
                            }}, 5000);
                            
                            const checkReady = setInterval(() => {{
                                if (sessionReady && ws.readyState === WebSocket.OPEN) {{
                                    clearInterval(checkReady);
                                    clearTimeout(timeout);
                                    resolve();
                                }} else if (ws.readyState === WebSocket.CLOSED) {{
                                    clearInterval(checkReady);
                                    clearTimeout(timeout);
                                    reject(new Error("WebSocket closed before session ready"));
                                }}
                            }}, 100);
                        }});
                        
                        sessionReady = true; // Mark as ready after connection
                        
                        // 3. Set up audio context
                        audioContext = new (window.AudioContext || window.webkitAudioContext)({{
                            sampleRate: 24000
                        }});
                        
                        // 4. Get microphone stream
                        console.log("Requesting microphone access...");
                        localStream = await navigator.mediaDevices.getUserMedia({{
                            audio: {{
                                sampleRate: 24000,
                                channelCount: 1,
                                echoCancellation: true,
                                noiseSuppression: true
                            }}
                        }});
                        console.log("Microphone access granted");
                        
                        // 5. Send audio chunks
                        const source = audioContext.createMediaStreamSource(localStream);
                        const processor = audioContext.createScriptProcessor(4096, 1, 1);
                        
                        processor.onaudioprocess = (e) => {{
                            if (!isConnected || !sessionReady || !ws || ws.readyState !== WebSocket.OPEN) return;
                            
                            const inputData = e.inputBuffer.getChannelData(0);
                            const pcm16 = new Int16Array(inputData.length);
                            for (let i = 0; i < inputData.length; i++) {{
                                const s = Math.max(-1, Math.min(1, inputData[i]));
                                pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                            }}
                            
                            const base64 = btoa(String.fromCharCode(...new Uint8Array(pcm16.buffer)));
                            try {{
                                ws.send(JSON.stringify({{
                                    type: "input_audio_buffer.append",
                                    audio: base64
                                }}));
                            }} catch (err) {{
                                console.error("Error sending audio:", err);
                            }}
                        }};
                        
                        source.connect(processor);
                        processor.connect(audioContext.destination);
                        
                        // Server VAD is enabled, so it will automatically detect speech and commit
                        // No need for manual periodic commits
                        console.log("Voice chat started successfully - Server VAD enabled, speak naturally");
                        
                    }} catch (error) {{
                        console.error("Error starting voice chat:", error);
                        updateStatus("idle");
                        alert("Error al iniciar: " + error.message + "\\n\\nRevisa la consola para más detalles.");
                        if (ws && ws.readyState === WebSocket.OPEN) {{
                            ws.close();
                        }}
                    }}
                }}
                
                function handleServerEvent(event) {{
                    console.log("Server event:", event.type, event);
                    
                    if (event.type === "response.audio.delta") {{
                        updateStatus("speaking");
                        playAudioChunk(event.delta);
                    }} else if (event.type === "response.audio.done") {{
                        updateStatus("listening");
                    }} else if (event.type === "input_audio_buffer.committed") {{
                        updateStatus("listening");
                    }} else if (event.type === "error") {{
                        console.error("OpenAI Realtime error:", event);
                        console.error("Error details:", JSON.stringify(event.error, null, 2));
                        updateStatus("idle");
                        const errorMsg = event.error?.message || event.error?.type || event.error?.code || JSON.stringify(event.error) || "Unknown error";
                        alert("Error: " + errorMsg + "\\n\\nRevisa la consola para más detalles.");
                        if (ws && ws.readyState === WebSocket.OPEN) {{
                            ws.close();
                        }}
                    }} else if (event.type === "session.created") {{
                        console.log("Session created:", event.session);
                    }} else if (event.type === "session.updated") {{
                        console.log("Session updated:", event.session);
                    }} else if (event.type === "session.updated.delta") {{
                        console.log("Session updated delta:", event);
                    }}
                }}
                
                function playAudioChunk(base64Audio) {{
                    if (!audioContext) return;
                    
                    try {{
                        const audioData = atob(base64Audio);
                        const audioBytes = new Uint8Array(audioData.length);
                        for (let i = 0; i < audioData.length; i++) {{
                            audioBytes[i] = audioData.charCodeAt(i);
                        }}
                        
                        const pcm16 = new Int16Array(audioBytes.buffer);
                        const float32 = new Float32Array(pcm16.length);
                        for (let i = 0; i < pcm16.length; i++) {{
                            float32[i] = pcm16[i] / 32768.0;
                        }}
                        
                        const audioBuffer = audioContext.createBuffer(1, float32.length, 24000);
                        audioBuffer.getChannelData(0).set(float32);
                        
                        // Add to queue instead of playing immediately
                        audioQueue.push(audioBuffer);
                        
                        // Start playing if not already playing
                        if (!isPlaying) {{
                            playNextInQueue();
                        }}
                    }} catch (error) {{
                        console.error("Error playing audio:", error);
                    }}
                }}
                
                function playNextInQueue() {{
                    if (audioQueue.length === 0) {{
                        isPlaying = false;
                        return;
                    }}
                    
                    isPlaying = true;
                    const audioBuffer = audioQueue.shift();
                    
                    const source = audioContext.createBufferSource();
                    source.buffer = audioBuffer;
                    source.connect(audioContext.destination);
                    
                    // Calculate when to start (now or scheduled time)
                    const currentTime = audioContext.currentTime;
                    const startTime = Math.max(currentTime, nextPlayTime);
                    
                    source.start(startTime);
                    
                    // Schedule next chunk
                    nextPlayTime = startTime + audioBuffer.duration;
                    
                    // When this chunk ends, play the next one
                    source.onended = () => {{
                        playNextInQueue();
                    }};
                }}
                
                async function stopVoiceChat() {{
                    try {{
                        isConnected = false;
                        
                        // Clear audio queue
                        audioQueue = [];
                        isPlaying = false;
                        nextPlayTime = 0;
                        
                        if (ws) {{
                            if (ws.close && typeof ws.close === 'function') {{
                                ws.close();
                            }}
                            ws = null;
                        }}
                        
                        if (localStream) {{
                            localStream.getTracks().forEach(track => track.stop());
                            localStream = null;
                        }}
                        
                        if (audioContext && audioContext.state !== "closed") {{
                            await audioContext.close();
                            audioContext = null;
                        }}
                        
                        updateStatus("idle");
                        console.log("Voice chat stopped");
                    }} catch (error) {{
                        console.error("Error stopping voice chat:", error);
                        updateStatus("idle");
                    }}
                }}
                
                // Listen for messages from Streamlit
                window.addEventListener("message", (event) => {{
                    if (event.data.type === "start") {{
                        startVoiceChat();
                    }} else if (event.data.type === "stop") {{
                        stopVoiceChat();
                    }}
                }});
                
                // Auto-start if status is listening
                if (currentStatus === "listening") {{
                    setTimeout(() => startVoiceChat(), 500);
                }}
            </script>
        </body>
        </html>
        """,
        height=0
    )


if __name__ == "__main__":
    main()