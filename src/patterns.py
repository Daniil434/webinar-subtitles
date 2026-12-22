"""Реализация паттернов проектирования (Singleton, Strategy, Facade) для сервиса субтитров."""

from abc import ABC, abstractmethod
from collections import OrderedDict
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from typing import Any
from fastapi import HTTPException
import whisper
from src.baseline_vosk import load_vosk_model, transcribe_vosk
from src.transcribe import segments_to_srt


class ModelRegistry:
    """Паттерн Singleton: потокобезопасный реестр и LRU-кэш загруженных моделей."""

    _instance: "ModelRegistry | None" = None
    _lock = threading.Lock()

    def __init__(self, max_models: int = 2) -> None:
        self._max_models = max_models
        self._cache: OrderedDict[str, Any] = OrderedDict()

    @classmethod
    def get_instance(cls) -> "ModelRegistry":
        """Возвращает единственный экземпляр реестра моделей."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def get_model(self, key: str, loader) -> Any:
        """Возвращает модель из кэша или загружает её с вытеснением самой старой."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
            model = loader()
            self._cache[key] = model
            if len(self._cache) > self._max_models:
                self._cache.popitem(last=False)
            return model


class TranscriberStrategy(ABC):
    """Паттерн Strategy: общий интерфейс алгоритмов распознавания речи."""

    @abstractmethod
    def transcribe(self, wav_path: Path, language: str | None) -> dict[str, Any]:
        """Выполняет распознавание речи и возвращает словарь с текстом, сегментами и метриками."""


class WhisperStrategy(TranscriberStrategy):
    """Конкретная стратегия распознавания на базе моделей OpenAI Whisper."""

    def __init__(self, model_name: str = "medium") -> None:
        self.model_name = model_name
        self.registry = ModelRegistry.get_instance()

    def transcribe(self, wav_path: Path, language: str | None) -> dict[str, Any]:
        model = self.registry.get_model(
            f"whisper:{self.model_name}",
            lambda: whisper.load_model(self.model_name),
        )
        started = time.perf_counter()
        result = model.transcribe(str(wav_path), language=language, fp16=False)
        elapsed = round(time.perf_counter() - started, 3)

        segments = result["segments"]
        avg_logprob = (
            round(sum(s.get("avg_logprob", 0.0) for s in segments) / len(segments), 3)
            if segments
            else None
        )
        return {
            "language": result.get("language", language),
            "elapsed_sec": elapsed,
            "segments": segments,
            "avg_logprob": avg_logprob,
            "text": result["text"].strip(),
        }


class VoskStrategy(TranscriberStrategy):
    """Конкретная стратегия распознавания на базе модели Vosk (baseline)."""

    def __init__(self, model_dir: Path = Path("models/vosk-model-small-ru-0.22")) -> None:
        self.model_dir = model_dir
        self.registry = ModelRegistry.get_instance()

    def transcribe(self, wav_path: Path, language: str | None) -> dict[str, Any]:
        model = self.registry.get_model(
            f"vosk:{self.model_dir}",
            lambda: load_vosk_model(self.model_dir),
        )
        text, elapsed = transcribe_vosk(wav_path, model)
        segments = [{"start": 0.0, "end": round(elapsed, 3), "text": text}] if text else []
        return {
            "language": language or "ru",
            "elapsed_sec": round(elapsed, 3),
            "segments": segments,
            "avg_logprob": None,
            "text": text,
        }


class AudioExtractor:
    """Подсистема извлечения и стандартизации аудиодорожки через FFmpeg."""

    def __init__(self, sample_rate: int = 16_000) -> None:
        self.sample_rate = sample_rate

    def to_wav_16k(self, src_path: Path, dst_path: Path) -> None:
        cmd = [
            "ffmpeg", "-y", "-i", str(src_path),
            "-vn", "-ac", "1", "-ar", str(self.sample_rate),
            str(dst_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise HTTPException(status_code=400, detail="Не удалось декодировать медиафайл через ffmpeg")


class TelemetryLogger:
    """Подсистема журналирования телеметрии обработанных запросов."""

    def __init__(self, log_path: Path = Path("logs/requests.jsonl")) -> None:
        self.log_path = log_path

    def write_log(self, record: dict[str, Any]) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


class SubtitleService:
    """Контекст паттерна Strategy: хранит текущую стратегию и делегирует ей распознавание."""

    def __init__(self, strategy: TranscriberStrategy) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: TranscriberStrategy) -> None:
        self._strategy = strategy

    def execute_transcription(self, wav_path: Path, language: str | None) -> dict[str, Any]:
        return self._strategy.transcribe(wav_path, language)


class SubtitlePipelineFacade:
    """Паттерн Facade: единая точка входа для полного цикла генерации субтитров."""

    def __init__(self) -> None:
        self.extractor = AudioExtractor()
        self.logger = TelemetryLogger()
        self.service = SubtitleService(WhisperStrategy())

    def _resolve_strategy(self, model_name: str) -> TranscriberStrategy:
        if model_name == "vosk":
            return VoskStrategy()
        return WhisperStrategy(model_name=model_name)

    def generate_subtitles(
            self,
            payload: bytes,
            filename: str,
            model_name: str = "medium",
            language: str = "ru",
    ) -> dict[str, Any]:
        suffix = Path(filename).suffix.lower()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            raw_path = tmp_dir / f"input{suffix}"
            wav_path = tmp_dir / "audio.wav"
            raw_path.write_bytes(payload)
            self.extractor.to_wav_16k(raw_path, wav_path)

            self.service.set_strategy(self._resolve_strategy(model_name))
            lang = None if language == "auto" else language
            asr_out = self.service.execute_transcription(wav_path, lang)

        segments = asr_out["segments"]
        text = asr_out["text"]
        response_data = {
            "model": model_name,
            "language": asr_out["language"],
            "elapsed_sec": asr_out["elapsed_sec"],
            "segments_count": len(segments),
            "avg_logprob": asr_out["avg_logprob"],
            "text": text,
            "srt": segments_to_srt(segments),
        }

        self.logger.write_log(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "filename": filename,
                "model": model_name,
                "language": response_data["language"],
                "elapsed_sec": response_data["elapsed_sec"],
                "segments_count": len(segments),
                "avg_logprob": response_data["avg_logprob"],
                "text_length": len(text),
            }
        )
        return response_data
