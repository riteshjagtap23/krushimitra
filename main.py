
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form
from services import voice_service
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

from services import crop_diagnosis, market_service, weather_service  # noqa: E402

app = FastAPI(title="KrushiMitra API", version="1.0.0")

# Open during development. Restrict allow_origins to your real domain in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

MAX_IMAGE_BYTES = 8 * 1024 * 1024  # 8 MB
MAX_AUDIO_BYTES = 15 * 1024 * 1024  # 15 MB


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/scan-crop")
async def scan_crop_api(image: UploadFile = File(...), language: str = Form("en")):
    image_bytes = await image.read()
    result = await crop_diagnosis.diagnose(image_bytes, image.content_type, language)
    return result

@app.get("/api/weather")
async def weather(lat: float, lon: float, lang: str = "en"):
    try:
        return await weather_service.get_weather(lat, lon, lang)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, f"Weather lookup failed: {exc}") from exc


@app.get("/api/market-prices")
async def market_prices(commodity: str = "Onion", state: str = "Maharashtra", district: str | None = None):
    try:
        return await market_service.get_prices(commodity, state, district)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, f"Market data lookup failed: {exc}") from exc


@app.post("/api/voice-query")
async def voice_query(audio: UploadFile = File(...), language: str = Form("en")):
    audio_bytes = await audio.read()
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(400, "Audio clip is too large (max 15 MB).")

    try:
        return await voice_service.handle_voice_query(audio_bytes, language)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, f"Voice assistant failed: {exc}") from exc


from services import voice_service

from fastapi import Form # Make sure this is at the top of your file with the other imports!

@app.post("/api/voice")
async def voice_query(audio: UploadFile = File(...), language: str = Form("en")):
    audio_bytes = await audio.read()
    ai_response_text, user_text, audio_b64 = await voice_service.process_audio(audio_bytes, language)
    return {
        "status": "success",
        "transcript": user_text,
        "answer": ai_response_text,
        "audio_base64": audio_b64 # 🎵 Sending the MP3 to the frontend!
    }
@app.get("/")
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")

app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="frontend")