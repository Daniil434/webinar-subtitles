"""Модуль базового решения (baseline) для распознавания русской речи на базе Vosk."""

import json
from pathlib import Path
import time
import wave
from vosk import KaldiRecognizer, Model, SetLogLevel

SetLogLevel(-1)


def load_vosk_model(model_dir: Path) -> Model:
    """Загружает локальную акустическую и языковую модель Vosk из указанной директории."""
    return Model(str(model_dir))


def transcribe_vosk(audio_path: Path, model: Model) -> tuple[str, float]:
    """
    Выполняет потоковое распознавание монофонического WAV-файла 16 кГц моделью Vosk.
    Возвращает кортеж из распознанного текста и времени обработки в секундах.
    """
    started = time.perf_counter()
    parts: list[str] = []
    with wave.open(str(audio_path), "rb") as wf:
        rec = KaldiRecognizer(model, wf.getframerate())
        while True:
            chunk = wf.readframes(4000)
            if not chunk:
                break
            if rec.AcceptWaveform(chunk):
                part = json.loads(rec.Result()).get("text", "")
                if part:
                    parts.append(part)
        tail = json.loads(rec.FinalResult()).get("text", "")
        if tail:
            parts.append(tail)
    elapsed = time.perf_counter() - started
    return " ".join(parts).strip(), elapsed
