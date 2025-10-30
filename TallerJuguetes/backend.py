from fastapi import FastAPI, UploadFile, File, HTTPException, Form, Path, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import Response, JSONResponse
from pydantic import BaseModel
import os
import base64
import google.generativeai as genai
from dotenv import load_dotenv
import httpx
import asyncio
import json
import websockets


GEMINI_MODEL_ID = os.getenv("GEMINI_MODEL_ID", "gemini-2.5-flash-image-preview")
# OpenAI Realtime API model
# Supported models: "gpt-4o-realtime-preview-2024-10-01", "gpt-4o-realtime-preview-2024-12-17"
# Override via OPENAI_REALTIME_MODEL env var
OPENAI_REALTIME_MODEL = os.getenv("OPENAI_REALTIME_MODEL", "gpt-4o-realtime-preview-2024-12-17")


def get_openai_api_key() -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set")
    return api_key


def get_api_key() -> str:
    # Prefer GOOGLE_API_KEY if present (common in Google SDKs), fallback to GEMINI_API_KEY
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY or GEMINI_API_KEY environment variable is not set")
    return api_key


def get_model():
    genai.configure(api_key=get_api_key())
    model_id = os.getenv("GEMINI_MODEL_ID", GEMINI_MODEL_ID)
    return genai.GenerativeModel(model_id)


load_dotenv()  # Load environment variables from .env if present

app = FastAPI(title="Taller de Juguetes - NanoBanana Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/transform", response_class=Response)
async def transform_image(
    file: UploadFile = File(...),
    prompt: str | None = Form(None),
    aspect_ratio: str | None = Form(None),
):
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Archivo vacío")

        # Prepare image as base64 for the model
        b64_data = base64.b64encode(content).decode()

        # Build prompt: default conversion or user-provided edit prompt
        prompt_text = prompt or (
            "This is a child's drawing of an imagined toy. "
            "Convert it into a realistic, high-quality product photo of the actual toy. "
            "Preserve the character, colors, and main shapes from the drawing. "
            "White or soft pastel studio background, soft lighting, photorealistic details, no text, no watermark."
        )

        model = get_model()
        # Basic retry/backoff on 429, honoring suggested retry_delay when present
        last_exc = None
        for _ in range(3):
            try:
                try:
                    response = model.generate_content([
                        # Per docs: provide prompt first, then image
                        prompt_text,
                        {
                            "inline_data": {
                                "mime_type": file.content_type or "image/png",
                                "data": b64_data,
                            }
                        },
                    ],
                    generation_config={
                        # Prefer image-only output when supported
                        "response_modalities": ["Image"],
                        **({
                            "image_generation_config": {"aspect_ratio": aspect_ratio}
                        } if aspect_ratio else {}),
                    })
                except Exception:
                    # Fallback for SDKs that don't support generation_config
                    response = model.generate_content([
                        prompt_text,
                        {
                            "inline_data": {
                                "mime_type": file.content_type or "image/png",
                                "data": b64_data,
                            }
                        },
                    ])
                last_exc = None
                break
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                if "429" in msg or "Quota" in msg or "internal error" in msg.lower():
                    # Extract retry seconds from message if available
                    delay_seconds = 3
                    try:
                        import re
                        m = re.search(r"retry(?:\s+in)?\s+(\d+(?:\.\d+)?)s", msg)
                        if not m:
                            m = re.search(r"retry_delay\s*\{\s*seconds:\s*(\d+)", msg)
                        if m:
                            delay_seconds = float(m.group(1))
                    except Exception:  # noqa: BLE001
                        pass
                    import time
                    time.sleep(min(max(delay_seconds, 2.0), 60.0))
                    last_exc = e
                    continue
                raise
        if last_exc:
            raise last_exc

        # Extract image bytes from response (robust to SDK variations)
        try:
            parts = []
            if hasattr(response, "parts") and response.parts:
                parts = response.parts
            elif hasattr(response, "candidates") and response.candidates:
                content_obj = getattr(response.candidates[0], "content", None)
                if content_obj and hasattr(content_obj, "parts"):
                    parts = content_obj.parts

            inline = None
            for p in parts:
                # Support both inline_data and inlineData
                data_holder = None
                if hasattr(p, "inline_data") and getattr(p.inline_data, "data", None):
                    data_holder = p.inline_data
                elif hasattr(p, "inlineData") and getattr(p.inlineData, "data", None):
                    data_holder = p.inlineData
                if data_holder is not None:
                    inline = data_holder
                    break

            if not inline:
                raise ValueError("No inline image in response")

            raw_data = getattr(inline, "data", None)
            out_mime = getattr(inline, "mime_type", None) or getattr(inline, "mimeType", None) or "image/png"

            # Some SDKs return bytes, others base64 string
            if isinstance(raw_data, (bytes, bytearray)):
                out_bytes = bytes(raw_data)
            else:
                out_bytes = base64.b64decode(raw_data)
        except Exception as e:  # noqa: BLE001
            raise HTTPException(status_code=500, detail=f"Respuesta del modelo inesperada: {e}") from e

        # Validate magic bytes to ensure it's an image, otherwise surface readable error
        sig = out_bytes[:12]
        is_png = sig.startswith(b"\x89PNG\r\n\x1a\n")
        is_jpeg = sig.startswith(b"\xff\xd8\xff")
        is_gif = sig.startswith(b"GIF8")
        is_webp = sig.startswith(b"RIFF") and b"WEBP" in out_bytes[8:16]
        if not (is_png or is_jpeg or is_gif or is_webp):
            preview = out_bytes[:200].decode(errors="ignore")
            raise HTTPException(status_code=502, detail=f"La respuesta no es una imagen. Vista previa: {preview}")

        return Response(content=out_bytes, media_type=out_mime)

    except HTTPException:
        raise
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Error procesando la imagen: {e}") from e


# OpenAI Realtime API endpoints

class ClientSecretRequest(BaseModel):
    expires_after_seconds: int = 600  # Default 10 minutes


@app.post("/api/realtime/client-secret")
async def create_client_secret(req: ClientSecretRequest | None = None):
    """Create a client secret for OpenAI Realtime API with Lorita Catalina configuration."""
    try:
        openai_key = get_openai_api_key()
        
        # Default session config for "Lorita Catalina la cuentacuentos"
        # Using speech-to-speech architecture as per Voice Agents docs
        model_name = os.getenv("OPENAI_REALTIME_MODEL", OPENAI_REALTIME_MODEL)
        session_config = {
            "type": "realtime",
            "model": model_name,
            "instructions": (
                "Eres Lorita Catalina, una loro amigable y creativa que ayuda a los niños a crear cuentos mágicos. "
                "Habla de forma entusiasta y con un tono infantil pero educado. "
                "Usa emojis ocasionalmente cuando sea apropiado. "
                "Ayuda a los niños a desarrollar historias divertidas y creativas. "
                "Cuando te presenten, di que te llamas Lorita Catalina."
            ),
            "output_modalities": ["audio"],
            "audio": {
                "input": {
                    "format": {
                        "type": "audio/pcm",
                        "rate": 24000
                    },
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.5,
                        "prefix_padding_ms": 300,
                        "silence_duration_ms": 200,
                        "create_response": True,
                        "interrupt_response": True
                    }
                },
                "output": {
                    "format": {
                        "type": "audio/pcm",
                        "rate": 24000
                    },
                    "voice": "alloy",
                    "speed": 1.0
                }
            },
            "max_output_tokens": "inf"
        }
        
        expires_seconds = req.expires_after_seconds if req else 600
        payload = {
            "expires_after": {
                "anchor": "created_at",
                "seconds": expires_seconds
            },
            "session": session_config
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.openai.com/v1/realtime/client_secrets",
                headers={
                    "Authorization": f"Bearer {openai_key}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=30.0
            )
            resp.raise_for_status()
            return JSONResponse(content=resp.json())
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"OpenAI API error: {e.response.text}")
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Error creando client secret: {e}") from e


class CreateCallRequest(BaseModel):
    sdp: str
    session: dict | None = None


@app.post("/api/realtime/calls")
async def create_call(req: CreateCallRequest):
    """Create a WebRTC call with OpenAI Realtime API."""
    try:
        openai_key = get_openai_api_key()
        
        # Prepare multipart form data as per OpenAI docs
        files = {
            "sdp": (None, req.sdp, "application/sdp")
        }
        data = {}
        if req.session:
            import json
            data["session"] = (None, json.dumps(req.session), "application/json")
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.openai.com/v1/realtime/calls",
                headers={"Authorization": f"Bearer {openai_key}"},
                files=files,
                data=data,
                timeout=30.0
            )
            resp.raise_for_status()
            # Extract call ID from Location header
            call_id = resp.headers.get("Location", "").split("/")[-1] if "Location" in resp.headers else None
            return JSONResponse(
                content={
                    "sdp": resp.text,
                    "call_id": call_id
                },
                headers={"Location": resp.headers.get("Location", "")}
            )
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"OpenAI API error: {e.response.text}")
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Error creando llamada: {e}") from e


@app.post("/api/realtime/calls/{call_id}/hangup")
async def hangup_call(call_id: str = Path(...)):
    """Hang up an active Realtime API call."""
    try:
        openai_key = get_openai_api_key()
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"https://api.openai.com/v1/realtime/calls/{call_id}/hangup",
                headers={"Authorization": f"Bearer {openai_key}"},
                timeout=30.0
            )
            resp.raise_for_status()
            return JSONResponse(content={"status": "hung_up"})
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"OpenAI API error: {e.response.text}")
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Error colgando llamada: {e}") from e


@app.websocket("/api/realtime/ws")
async def realtime_websocket(websocket: WebSocket):
    """WebSocket proxy for OpenAI Realtime API - adds required headers."""
    await websocket.accept()
    
    try:
        openai_key = get_openai_api_key()
        model = os.getenv("OPENAI_REALTIME_MODEL", OPENAI_REALTIME_MODEL)
        
        # Connect to OpenAI Realtime API with proper headers
        openai_ws_url = f"wss://api.openai.com/v1/realtime?model={model}"
        
        async with websockets.connect(
            openai_ws_url,
            additional_headers={
                "Authorization": f"Bearer {openai_key}",
                "OpenAI-Beta": "realtime=v1"
            },
            ping_interval=10,
            ping_timeout=10,
            max_size=10_000_000
        ) as openai_ws:
            print(f"Connected to OpenAI Realtime API: {model}")
            
            # Bidirectional message forwarding
            async def forward_to_openai():
                """Forward messages from client to OpenAI"""
                try:
                    while True:
                        try:
                            message = await websocket.receive_text()
                            await openai_ws.send(message)
                        except WebSocketDisconnect:
                            break
                        except Exception as e:
                            print(f"Error forwarding to OpenAI: {e}")
                            break
                except Exception as e:
                    print(f"forward_to_openai error: {e}")
            
            async def forward_to_client():
                """Forward messages from OpenAI to client"""
                try:
                    async for message in openai_ws:
                        try:
                            await websocket.send_text(message)
                        except Exception as e:
                            print(f"Error forwarding to client: {e}")
                            break
                except Exception as e:
                    print(f"forward_to_client error: {e}")
            
            # Run both directions concurrently
            await asyncio.gather(
                forward_to_openai(),
                forward_to_client(),
                return_exceptions=True
            )
    
    except RuntimeError as e:
        await websocket.send_json({"type": "error", "error": {"message": str(e)}})
        await websocket.close()
    except Exception as e:
        print(f"WebSocket proxy error: {e}")
        try:
            await websocket.send_json({"type": "error", "error": {"message": str(e)}})
            await websocket.close()
        except:
            pass


# Run with: uvicorn TallerJuguetes.backend:app --host 0.0.0.0 --port 8000

