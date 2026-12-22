"""REST API сервис автоматической генерации субтитров на базе FastAPI и OpenAI Whisper."""

from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from src.patterns import SubtitlePipelineFacade

ALLOWED_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".mp4", ".mkv", ".webm"}
ALLOWED_MODELS = {"tiny", "base", "small", "medium", "vosk"}
LOG_PATH = Path("logs/requests.jsonl")

app = FastAPI(title="Webinar Subtitles API", version="1.0.0")
facade = SubtitlePipelineFacade()


@app.get("/health")
def health() -> dict[str, str]:
    """Эндпоинт проверки работоспособности сервиса (health check)."""
    return {"status": "ok"}


@app.post("/transcribe")
async def transcribe(
        file: UploadFile = File(...),
        model_name: str = Form("medium"),
        language: str = Form("ru"),
) -> dict:
    """Принимает медиафайл и передаёт обработку в фасад SubtitlePipelineFacade."""
    if model_name not in ALLOWED_MODELS:
        raise HTTPException(status_code=400, detail=f"Неподдерживаемая модель: {model_name}")

    filename = file.filename or ""
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail=f"Неподдерживаемый формат: {suffix or 'без расширения'}")

    payload = await file.read()
    if not payload:
        raise HTTPException(status_code=400, detail="Пустой файл")

    return facade.generate_subtitles(
        payload=payload,
        filename=filename,
        model_name=model_name,
        language=language,
    )
