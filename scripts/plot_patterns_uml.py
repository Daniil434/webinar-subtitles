"""Генератор UML-диаграммы классов после реинжиниринга (Контрольная работа)."""

from pathlib import Path
import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_DIR = Path("reports")
OUT_DIR.mkdir(exist_ok=True)


def draw_uml_class(
        ax,
        x: float,
        y: float,
        w: float,
        title: str,
        attrs: list[str],
        methods: list[str],
        stereotype: str | None = None,
        bg: str = "#FFFFFF",
) -> tuple[float, float, float, float]:
    """Рисует трехсекционный блок класса UML и возвращает его границы (x, y, w, h)."""
    line_h = 0.25
    head_h = 0.56 if stereotype else 0.38
    attr_h = max(0.32, len(attrs) * line_h + 0.14)
    meth_h = max(0.36, len(methods) * line_h + 0.14)
    total_h = head_h + attr_h + meth_h

    # Общая рамка
    ax.add_patch(patches.Rectangle((x, y), w, total_h, facecolor=bg, edgecolor="black", lw=1.3, zorder=3))
    # Разделители секций
    y_attr_top = y + total_h - head_h
    y_meth_top = y + meth_h
    ax.plot([x, x + w], [y_attr_top, y_attr_top], color="black", lw=1.1, zorder=4)
    ax.plot([x, x + w], [y_meth_top, y_meth_top], color="black", lw=1.1, zorder=4)

    # Заголовок
    if stereotype:
        ax.text(x + w / 2, y + total_h - 0.14, f"«{stereotype}»", ha="center", va="top", fontsize=7.6, style="italic", zorder=5)
        ax.text(x + w / 2, y + total_h - 0.33, title, ha="center", va="top", fontsize=8.8, fontweight="bold", zorder=5)
    else:
        ax.text(x + w / 2, y + total_h - 0.18, title, ha="center", va="top", fontsize=8.8, fontweight="bold", zorder=5)

    # Атрибуты
    for idx, attr in enumerate(attrs):
        ax.text(x + 0.1, y_attr_top - 0.12 - idx * line_h, attr, ha="left", va="top", fontsize=7.6, zorder=5)

    # Методы
    for idx, meth in enumerate(methods):
        ax.text(x + 0.1, y_meth_top - 0.12 - idx * line_h, meth, ha="left", va="top", fontsize=7.6, zorder=5)

    return x, y, w, total_h


def build_class_diagram() -> None:
    """Строит и сохраняет диаграмму классов в reports/kr_patterns_uml.png."""
    fig, ax = plt.subplots(figsize=(15.0, 9.5), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10.5)
    ax.axis("off")

    # 1. Фасад (центр-лево)
    draw_uml_class(
        ax,
        0.5,
        5.5,
        4.6,
        "SubtitlePipelineFacade",
        [
            "- extractor: AudioExtractor",
            "- formatter: SrtFormatter",
            "- logger: TelemetryLogger",
        ],
        [
            "+ generate_subtitles(file, model, lang): dict",
            "- resolve_strategy(model): TranscriberStrategy",
        ],
        stereotype="Facade",
        bg="#F8FAFC",
    )

    # 2. Вспомогательные классы подсистемы (низ-лево)
    draw_uml_class(
        ax,
        0.4,
        1.2,
        2.3,
        "AudioExtractor",
        ["- sample_rate: int = 16000"],
        ["+ to_wav_16k(src, dst): None"],
    )
    draw_uml_class(
        ax,
        2.95,
        1.2,
        2.3,
        "SrtFormatter",
        [],
        ["+ format_ts(sec): str", "+ build_srt(segments): str"],
    )
    draw_uml_class(
        ax,
        5.5,
        1.2,
        2.4,
        "TelemetryLogger",
        ["- log_path: Path"],
        ["+ write_log(record: dict): None"],
    )

    # 3. Интерфейс Стратегии (верх-право)
    draw_uml_class(
        ax,
        8.2,
        7.5,
        4.5,
        "TranscriberStrategy",
        [],
        ["+ transcribe(wav_path: Path, lang: str): tuple"],
        stereotype="interface",
        bg="#EFF6FF",
    )

    # 4. Конкретные стратегии (центр-право)
    draw_uml_class(
        ax,
        6.8,
        4.3,
        3.6,
        "WhisperStrategy",
        ["- model_name: str", "- registry: ModelRegistry"],
        ["+ transcribe(wav_path, lang): tuple"],
    )
    draw_uml_class(
        ax,
        11.0,
        4.3,
        3.6,
        "VoskStrategy",
        ["- model_dir: Path", "- registry: ModelRegistry"],
        ["+ transcribe(wav_path, lang): tuple"],
    )

    # 5. Одиночка ModelRegistry (низ-право)
    draw_uml_class(
        ax,
        9.4,
        0.9,
        4.6,
        "ModelRegistry",
        [
            "- _instance: ModelRegistry",
            "- _cache: dict[str, Any]",
        ],
        [
            "+ get_instance(): ModelRegistry",
            "+ get_model(key: str): Any",
        ],
        stereotype="Singleton",
        bg="#FEFCE8",
    )

    # Связи Фасада с подсистемами (ассоциации / композиция)
    ax.annotate("", xy=(1.55, 2.75), xytext=(1.8, 5.5), arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.annotate("", xy=(4.1, 2.95), xytext=(3.3, 5.5), arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.annotate("", xy=(6.5, 2.75), xytext=(4.6, 5.5), arrowprops=dict(arrowstyle="->", lw=1.1))

    # Связь Фасада с интерфейсом Стратегии (агрегация / вызов)
    ax.annotate("", xy=(8.2, 8.2), xytext=(5.1, 7.2), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.text(6.55, 7.95, "«uses»", ha="center", va="center", fontsize=8.0, style="italic")

    # Реализация интерфейса Стратегии (пунктир + полый треугольник)
    realize_style = dict(
        arrowstyle="-|>,head_length=0.85,head_width=0.5",
        linestyle="--",
        facecolor="white",
        edgecolor="black",
        lw=1.2,
    )
    ax.annotate("", xy=(9.7, 7.5), xytext=(8.6, 6.05), arrowprops=realize_style)
    ax.annotate("", xy=(11.2, 7.5), xytext=(12.6, 6.05), arrowprops=realize_style)

    # Зависимость стратегий от Singleton ModelRegistry
    dep_style = dict(arrowstyle="->,head_length=0.65,head_width=0.38", linestyle="--", color="black", lw=1.1)
    ax.annotate("", xy=(10.7, 2.85), xytext=(8.8, 4.3), arrowprops=dep_style)
    ax.annotate("", xy=(12.3, 2.85), xytext=(12.8, 4.3), arrowprops=dep_style)
    ax.text(10.8, 3.6, "«get_instance»", ha="center", va="center", fontsize=7.6, style="italic")

    plt.tight_layout()
    plt.savefig(OUT_DIR / "kr_patterns_uml.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    build_class_diagram()
    print("Готово: reports/kr_patterns_uml.png")
