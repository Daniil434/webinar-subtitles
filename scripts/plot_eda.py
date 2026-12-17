"""Скрипт генерации гистограмм длительности аудиозаписей и числа слов для отчёта EDA."""

import json
from pathlib import Path
import matplotlib.pyplot as plt

REF_DIR = Path("data/reference")
OUT_DIR = Path("reports")

def build_plots() -> None:
    """Строит и сохраняет графики распределения длительностей и длины транскрипций."""
    OUT_DIR.mkdir(exist_ok=True)
    rows = []
    for split in ("val", "test"):
        with (REF_DIR / f"{split}.jsonl").open(encoding="utf-8") as f:
            rows.extend(json.loads(line) for line in f if line.strip())

    durations = [r["duration_sec"] for r in rows]
    word_counts = [len(r["reference"].split()) for r in rows]

    plt.figure(figsize=(7, 4), dpi=150)
    plt.hist(durations, bins=25, color="#4A90E2", edgecolor="black")
    plt.title(f"Распределение длительности аудиозаписей (n = {len(rows)})")
    plt.xlabel("Длительность, с")
    plt.ylabel("Количество записей")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "eda_durations.png")
    plt.close()

    plt.figure(figsize=(7, 4), dpi=150)
    plt.hist(word_counts, bins=range(1, max(word_counts) + 2), color="#76BA1B", edgecolor="black", align="left")
    plt.title("Распределение количества слов в эталонных транскрипциях")
    plt.xlabel("Количество слов")
    plt.ylabel("Количество записей")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "eda_words.png")
    plt.close()


if __name__ == "__main__":
    build_plots()
    print("Графики сохранены в reports/eda_durations.png и reports/eda_words.png")
