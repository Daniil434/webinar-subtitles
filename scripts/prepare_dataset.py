"""Скрипт загрузки, фильтрации и разбиения открытого речевого корпуса на val и test."""

import io
import json
import random
from pathlib import Path
from datasets import Audio, load_dataset
import librosa
import soundfile as sf

RAW_DIR = Path("data/raw/ru")
REF_DIR = Path("data/reference")
RAW_DIR.mkdir(parents=True, exist_ok=True)
REF_DIR.mkdir(parents=True, exist_ok=True)

RECORDS_COUNT = 120
VAL_RECORDS = 20
REF_RECORDS = RECORDS_COUNT

def prepare() -> None:
    """Выгружает аудиозаписи, приводит их к WAV 16 кГц моно и формирует манифесты JSONL."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    REF_DIR.mkdir(parents=True, exist_ok=True)

    #"bond005/sberdevices_golos_10h_crowd"
    ds = load_dataset("bond005/rulibrispeech", split="validation")
    ds = ds.cast_column("audio", Audio(decode=False))

    records: list[dict] = []
    for idx, row in enumerate(ds):
        text = (row.get("transcription") or "").strip()
        audio = row["audio"]
        if audio.get("bytes") is not None:
            samples, sr = sf.read(io.BytesIO(audio["bytes"]), dtype="float32")
        else:
            samples, sr = sf.read(audio["path"], dtype="float32")

        if samples.ndim > 1:
            samples = samples.mean(axis=1)
        if sr != 16_000:
            samples = librosa.resample(samples, orig_sr=sr, target_sr=16_000)
            sr = 16_000

        duration = len(samples) / sr
        if not text or duration < 2.0:
            continue

        wav_path = RAW_DIR / f"utt_{idx:04d}.wav"
        sf.write(wav_path, samples, sr)
        records.append(
            {
                "id": f"utt_{idx:04d}",
                "audio_path": str(wav_path),
                "reference": text,
                "duration_sec": round(duration, 3),
            }
        )
        if len(records) >= RECORDS_COUNT:
            break

    random.Random(42).shuffle(records)
    splits = {
        "val": records[:VAL_RECORDS],
        "test": records[VAL_RECORDS:RECORDS_COUNT],
    }

    for split_name, items in splits.items():
        out = REF_DIR / f"{split_name}.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"{split_name}: {len(items)} записей -> {out}")


if __name__ == "__main__":
    prepare()
