"""Модуль нейросетевой транскрибации речи и формирования субтитров в формате .srt."""

from pathlib import Path
import time
import whisper


def format_srt_timestamp(seconds: float) -> str:
    """Преобразует время в секундах в формат таймкода SubRip (ЧЧ:ММ:СС,ммм)."""
    total_ms = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"

def segments_to_srt(segments: list[dict]) -> str:
    """Формирует текстовое содержимое файла субтитров .srt из списка сегментов."""
    blocks: list[str] = []
    for index, seg in enumerate(segments, start=1):
        start = format_srt_timestamp(seg["start"])
        end = format_srt_timestamp(seg["end"])
        text = seg["text"].strip()
        if not text:
            continue
        blocks.append(f"{index}\n{start} --> {end}\n{text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def transcribe_file(
        audio_path: Path,
        model_name: str = "base",
        language: str | None = "ru",
) -> tuple[str, list[dict], float]:
    """Выполняет распознавание аудиофайла выбранной моделью Whisper."""
    model = whisper.load_model(model_name)
    started = time.perf_counter()
    result = model.transcribe(str(audio_path), language=language, fp16=False)
    elapsed = time.perf_counter() - started
    return result["text"].strip(), result["segments"], elapsed


if __name__ == "__main__":
    sample = Path("data/raw/sample.wav")
    text, segments, elapsed = transcribe_file(sample, model_name="base", language="ru")
    out_path = Path("data/raw/sample.srt")
    out_path.write_text(segments_to_srt(segments), encoding="utf-8")
    print(f"Время: {elapsed:.2f} с | Сегментов: {len(segments)}")
    print(text)
