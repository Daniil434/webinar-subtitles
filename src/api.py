"""REST API сервис автоматической генерации субтитров на базе FastAPI и OpenAI Whisper."""

from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import tempfile
import time
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
import whisper
from src.transcribe import segments_to_srt

ALLOWED_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".mp4", ".mkv", ".webm"}
ALLOWED_MODELS = {"tiny", "base", "small", "medium"}
LOG_PATH = Path("logs/requests.jsonl")

app = FastAPI(title="Webinar Subtitles API", version="1.0.0")

@lru_cache(maxsize=2)
def get_model(model_name: str):
    """Загружает веса модели Whisper и кэширует до двух конфигураций в оперативной памяти."""
    return whisper.load_model(model_name)

def extract_audio_16k(src_path: Path, dst_path: Path) -> None:
    """Извлекает аудиодорожку из медиафайла и приводит её к формату WAV 16 кГц моно."""
    cmd = [
        "ffmpeg", "-y", "-i", str(src_path),
        "-vn", "-ac", "1", "-ar", "16000",
        str(dst_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise HTTPException(status_code=400, detail="Не удалось декодировать медиафайл через ffmpeg")

def write_request_log(record: dict) -> None:
    """Записывает телеметрию обработанного запроса в журнал формата JSON Lines."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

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
    """Принимает медиафайл, выполняет транскрибацию и возвращает текст с разметкой .srt."""
    if model_name not in ALLOWED_MODELS:
        raise HTTPException(status_code=400, detail=f"Неподдерживаемая модель: {model_name}")

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail=f"Неподдерживаемый формат: {suffix or 'без расширения'}")

    payload = await file.read()
    if not payload:
        raise HTTPException(status_code=400, detail="Пустой файл")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        raw_path = tmp_dir / f"input{suffix}"
        wav_path = tmp_dir / "audio.wav"
        raw_path.write_bytes(payload)
        extract_audio_16k(raw_path, wav_path)

        model = get_model(model_name)
        started = time.perf_counter()
        result = model.transcribe(
            str(wav_path),
            language=None if language == "auto" else language,
            fp16=False,
        )
        elapsed = round(time.perf_counter() - started, 3)

    segments = result["segments"]
    text = result["text"].strip()
    avg_logprob = round(
        sum(s.get("avg_logprob", 0.0) for s in segments) / len(segments), 3
    ) if segments else None

    response_data = {
        "model": model_name,
        "language": result.get("language", language),
        "elapsed_sec": elapsed,
        "segments_count": len(segments),
        "avg_logprob": avg_logprob,
        "text": text,
        "srt": segments_to_srt(segments),
    }

    write_request_log(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "filename": file.filename,
            "model": model_name,
            "language": response_data["language"],
            "elapsed_sec": elapsed,
            "segments_count": len(segments),
            "avg_logprob": avg_logprob,
            "text_length": len(text),
        }
    )
    return response_data
