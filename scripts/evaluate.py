"""Скрипт сравнительной оценки моделей Whisper и Vosk (WER, CER, RTF, RAM и подгруппы длин)."""

import argparse
import json
from pathlib import Path
import re
import time
import os
import psutil
from jiwer import cer, wer
import whisper
from src.baseline_vosk import load_vosk_model, transcribe_vosk
from num2words import num2words

VOSK_DIR = Path("models/vosk-model-small-ru-0.22")


def normalize_text(text: str) -> str:
    """Приводит текст к единому виду: нижний регистр, замена «ё», числа прописью, без пунктуации."""
    text = text.lower().replace("ё", "е")
    text = re.sub(
        r"\b\d+\b",
        lambda m: num2words(int(m.group(0)), lang="ru"),
        text,
    )
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def evaluate_rows(rows: list[dict], predict_fn) -> dict:
    """Вычисляет WER, CER, RTF, пиковую RAM и WER по подгруппам длительности на наборе записей."""
    process = psutil.Process(os.getpid())
    refs, hyps = [], []
    total_audio, total_infer = 0.0, 0.0
    max_ram_mb = 0.0
    errors = []

    # Группы для пункта 2.3.1 (анализ по подгруппам)
    groups = {"short (<3s)": ([], []), "medium (3-5s)": ([], []), "long (>5s)": ([], [])}

    for row in rows:
        hyp_raw, elapsed = predict_fn(Path(row["audio_path"]))

        # Замер RAM (пункт 2.3.3)
        ram_mb = process.memory_info().rss / (1024 * 1024)
        max_ram_mb = max(max_ram_mb, ram_mb)

        ref = normalize_text(row["reference"])
        hyp = normalize_text(hyp_raw)
        refs.append(ref)
        hyps.append(hyp)

        dur = row["duration_sec"]
        total_audio += dur
        total_infer += elapsed

        grp_key = "short (<3s)" if dur < 3.0 else ("medium (3-5s)" if dur <= 5.0 else "long (>5s)")
        groups[grp_key][0].append(ref)
        groups[grp_key][1].append(hyp)

        if ref != hyp:
            errors.append({"id": row["id"], "ref": ref, "hyp": hyp, "hyp_raw": hyp_raw})

    group_metrics = {
        k: round(wer(v[0], v[1]) * 100, 2) if v[0] else 0.0
        for k, v in groups.items()
    }

    return {
        "wer_pct": round(wer(refs, hyps) * 100, 2),
        "cer_pct": round(cer(refs, hyps) * 100, 2),
        "rtf": round(total_infer / total_audio, 3),
        "max_ram_mb": round(max_ram_mb, 1),
        "subgroup_wer": group_metrics,
        "errors": errors,
    }


def main() -> None:
    """Запускает оценку baseline и выбранной модели Whisper и сохраняет JSON-отчёт."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("val", "test"), default="val")
    parser.add_argument("--whisper-model", default="base")
    args = parser.parse_args()

    split_path = Path("data/reference") / f"{args.split}.jsonl"
    rows = [json.loads(line) for line in split_path.open(encoding="utf-8") if line.strip()]

    vosk_model = load_vosk_model(VOSK_DIR)
    vosk_res = evaluate_rows(rows, lambda p: transcribe_vosk(p, vosk_model))

    w_model = whisper.load_model(args.whisper_model)

    def run_whisper(path: Path) -> tuple[str, float]:
        started = time.perf_counter()
        out = w_model.transcribe(str(path), language="ru", fp16=False)
        return out["text"].strip(), time.perf_counter() - started

    whisper_res = evaluate_rows(rows, run_whisper)

    for name, res in (("vosk-small-ru", vosk_res), (f"whisper-{args.whisper_model}", whisper_res)):
        print(
            f"{name:16s} | WER={res['wer_pct']:6.2f}% | CER={res['cer_pct']:6.2f}% | "
            f"RTF={res['rtf']:.3f} | несовпадений={len(res['errors'])}/{len(rows)}"
        )

    out_dir = Path("reports")
    out_dir.mkdir(exist_ok=True)
    report_path = out_dir / f"eval_{args.split}_{args.whisper_model}.json"
    report_path.write_text(
        json.dumps({"vosk": vosk_res, "whisper": whisper_res}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Отчёт и примеры ошибок сохранены в {report_path}")


if __name__ == "__main__":
    main()
