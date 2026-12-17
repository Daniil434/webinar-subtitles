"""Скрипт разведочного анализа (EDA) и расчёта статистик «паспорта» датасета."""

import json
from pathlib import Path

REF_DIR = Path("data/reference")


def load_split(name: str) -> list[dict]:
    """Считывает записи указанного сплита (val или test) из JSONL-манифеста."""
    path = REF_DIR / f"{name}.jsonl"
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main() -> None:
    """Выводит сводную статистику длительностей, числа слов, пропусков и дубликатов."""
    all_rows: list[dict] = []
    for split in ("val", "test"):
        rows = load_split(split)
        all_rows.extend(rows)
        durations = [r["duration_sec"] for r in rows]
        words = [len(r["reference"].split()) for r in rows]
        total_sec = sum(durations)
        print(
            f"[{split}] n={len(rows)} | суммарно={total_sec:.1f} с ({total_sec / 60:.2f} мин) | "
            f"мин/ср/макс={min(durations):.2f}/{total_sec / len(rows):.2f}/{max(durations):.2f} с | "
            f"ср. слов={sum(words) / len(words):.1f}"
        )

    missing_audio = sum(not Path(r["audio_path"]).exists() for r in all_rows)
    empty_text = sum(not r["reference"].strip() for r in all_rows)
    norm_texts = [r["reference"].strip().lower() for r in all_rows]
    dup_texts = len(norm_texts) - len(set(norm_texts))

    print(
        f"[итого] n={len(all_rows)} | битых путей={missing_audio} | "
        f"пустых текстов={empty_text} | дубликатов текста={dup_texts}"
    )


if __name__ == "__main__":
    main()
