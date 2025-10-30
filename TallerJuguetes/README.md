## Taller de Juguetes Mágicos

Requisitos (Windows PowerShell):

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r TallerJuguetes/requirements.txt
```

Configura tu clave del modelo (Nano Banana / Gemini 2.5 Flash Image Preview):

```bash
$Env:GEMINI_API_KEY = "TU_CLAVE"
```

Modelo por defecto: `gemini-2.5-flash-image-preview`. Puedes cambiarlo vía env:

```bash
$Env:GEMINI_MODEL_ID = "gemini-2.5-flash-preview-image"  # ejemplo
```

También puedes probar el ID estable sin "preview":

```bash
$Env:GEMINI_MODEL_ID = "gemini-2.5-flash-image"
```

Levanta el backend FastAPI:

```bash
uvicorn TallerJuguetes.backend:app --host 0.0.0.0 --port 8000
```

Opcional: si el backend no corre en localhost:8000, define `BACKEND_URL` para el frontend:

```bash
$Env:BACKEND_URL = "http://localhost:8000"
```

Ejecuta la app multipágina (inicio en `TallerJuguetes/Home.py`):

```bash
streamlit run TallerJuguetes/Home.py
```

Sube un dibujo PNG/JPG y pulsa “¡Convertir en juguete real!”. Verás un spinner y la imagen devuelta por el modelo.

Basado en las indicaciones y endpoints descritos aquí: [Guía Nano Banana (Gemini 2.5 Flash Image Preview)](https://apidog.com/es/blog/nano-banana-via-api-es/)

### Notas sobre cuotas y modo demo

Si ves un error 429 de cuota en el backend, configura facturación/plan en tu cuenta o usa modo demo sin llamadas al modelo:

```bash
# .env
USE_MOCK_NANOBANANA=true
```

Con `USE_MOCK_NANOBANANA=true`, el backend devolverá la misma imagen subida (para probar el flujo UI).

### UI avanzada

- Puedes establecer un video de robot para el “spinner” durante el procesamiento. Coloca un archivo en `TallerJuguetes/assets/robot.mp4` o define una ruta alternativa con:

```bash
$Env:ROBOT_VIDEO = "C:\\ruta\\a\\tu\\robot.mp4"
```

- Los resultados se guardan automáticamente en `TallerJuguetes/outputs/` con el nombre que elijas en la UI y puedes descargarlos desde el botón “Descargar imagen”.

### OpenAI Realtime API (Cuentacuentos con IA)

Para usar el chat de voz con Lorita Catalina, configura tu clave de OpenAI:

```bash
# .env
OPENAI_API_KEY=tu_clave_openai
```

**Modelo más económico**: Por defecto usa `gpt-realtime-2025-08-25`. Para usar un modelo más barato (si está disponible):

```bash
# .env
OPENAI_REALTIME_MODEL=gpt-audio-mini
```

**Endpoints disponibles:**
- `POST /api/realtime/client-secret` - Genera un client secret para autenticación WebRTC
- `POST /api/realtime/calls` - Crea una llamada WebRTC con OpenAI
- `POST /api/realtime/calls/{call_id}/hangup` - Cuelga una llamada activa

La configuración usa arquitectura speech-to-speech según la [documentación de Voice Agents](https://platform.openai.com/docs/guides/voice-agents).


