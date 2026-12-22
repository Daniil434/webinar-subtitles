"""Генератор строгих диаграмм IDEF0 (уровни A-0 и A0) в высоком разрешении."""

from pathlib import Path
import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_DIR = Path("reports")
OUT_DIR.mkdir(exist_ok=True)


def draw_idef0_box(
        ax,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        code: str,
        fontsize: int = 10,
) -> None:
    """Рисует функциональный блок IDEF0 с кодом в правом нижнем углу."""
    rect = patches.Rectangle(
        (x, y),
        w,
        h,
        linewidth=1.6,
        edgecolor="black",
        facecolor="white",
        zorder=3,
    )
    ax.add_patch(rect)
    ax.text(
        x + w / 2,
        y + h / 2 + 0.08,
        title,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight="bold",
        zorder=4,
        )
    ax.text(
        x + w - 0.12,
        y + 0.1,
        code,
        ha="right",
        va="bottom",
        fontsize=fontsize - 1,
        zorder=4,
        )


def draw_arrow(ax, pts: list[tuple[float, float]]) -> None:
    """Рисует ортогональную ломаную линию со стрелкой на последнем сегменте."""
    for i in range(len(pts) - 2):
        ax.plot(
            [pts[i][0], pts[i + 1][0]],
            [pts[i][1], pts[i + 1][1]],
            color="black",
            lw=1.2,
            zorder=2,
        )
    ax.annotate(
        "",
        xy=pts[-1],
        xytext=pts[-2],
        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2, mutation_scale=13),
        zorder=2,
    )


def build_a_minus_0() -> None:
    """Строит контекстную диаграмму уровня A-0."""
    fig, ax = plt.subplots(figsize=(11.69, 8.27), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis("off")

    bx, by, bw, bh = 4.5, 3.8, 5.0, 2.4
    draw_idef0_box(
        ax,
        bx,
        by,
        bw,
        bh,
        "Сгенерировать субтитры\nк записи вебинара",
        "A0",
        fontsize=11,
    )

    # Вход (слева)
    draw_arrow(ax, [(0.8, 5.0), (bx, 5.0)])
    ax.text(2.6, 5.15, "Медиафайл вебинара\n(.mp4, .wav, .mp3 и др.)", ha="center", va="bottom", fontsize=9.5)

    # Управление (сверху)
    controls = [
        (5.3, "Параметры конфигурации\n(модель, язык)"),
        (7.0, "Спецификация\nформата .srt"),
        (8.7, "Правила валидации\nвходных данных"),
    ]
    for cx, label in controls:
        draw_arrow(ax, [(cx, 8.3), (cx, by + bh)])
        ax.text(cx, 8.45, label, ha="center", va="bottom", fontsize=9)

    # Выходы (справа)
    outputs = [
        (5.6, "Файл субтитров (.srt)\nи текст расшифровки"),
        (5.0, "Запись телеметрии\nв журнал логов"),
        (4.3, "Сообщение об ошибке\n(при невалидных данных)"),
    ]
    for oy, label in outputs:
        draw_arrow(ax, [(bx + bw, oy), (13.2, oy)])
        ax.text(11.35, oy + 0.08, label, ha="center", va="bottom", fontsize=9)

    # Механизмы (снизу)
    mechs = [
        (5.1, "Пользователь\n(Streamlit)"),
        (6.4, "REST API\n(FastAPI)"),
        (7.7, "Утилита\nFFmpeg"),
        (9.0, "Нейросеть\nWhisper"),
    ]
    for mx, label in mechs:
        draw_arrow(ax, [(mx, 1.8), (mx, by)])
        ax.text(mx, 1.65, label, ha="center", va="top", fontsize=9)

    ax.text(7.0, 0.4, "Уровень: A-0   |   Точка зрения: Разработчик и пользователь сервиса", ha="center", fontsize=9, color="#333333")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "idef0_A_minus_0.png", bbox_inches="tight")
    plt.close()


def build_a0() -> None:
    """Строит диаграмму декомпозиции 1-го уровня (A0) на 4 функциональных блока."""
    fig, ax = plt.subplots(figsize=(14.0, 9.5), dpi=300)
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 12)
    ax.axis("off")

    bw, bh = 3.1, 1.5
    boxes = {
        "A1": (1.8, 8.2, "Принять и\nпровалидировать запрос"),
        "A2": (5.6, 6.1, "Извлечь и\nстандартизировать аудио"),
        "A3": (9.4, 4.0, "Выполнить распознавание\nречи и сегментацию"),
        "A4": (13.2, 1.9, "Сформировать субтитры\nи зафиксировать лог"),
    }
    for code, (x, y, title) in boxes.items():
        draw_idef0_box(ax, x, y, bw, bh, title, code, fontsize=9.5)

    # Внешний вход -> A1
    draw_arrow(ax, [(0.2, 8.95), (1.8, 8.95)])
    ax.text(0.95, 9.1, "Медиафайл\nвебинара", ha="center", va="bottom", fontsize=8.5)

    # Межблочные переходы (выход -> вход следующего блока)
    draw_arrow(ax, [(4.9, 8.75), (5.25, 8.75), (5.25, 6.85), (5.6, 6.85)])
    ax.text(5.25, 7.85, "Проверенный\nмедиафайл", ha="left", va="center", fontsize=8)

    draw_arrow(ax, [(8.7, 6.85), (9.05, 6.85), (9.05, 4.75), (9.4, 4.75)])
    ax.text(9.05, 5.8, "Аудиофайл\nWAV 16 кГц", ha="left", va="center", fontsize=8)

    draw_arrow(ax, [(12.5, 4.75), (12.85, 4.75), (12.85, 2.65), (13.2, 2.65)])
    ax.text(12.85, 3.7, "Сегменты текста\nи таймкоды", ha="left", va="center", fontsize=8)

    # Внешние выходы
    draw_arrow(ax, [(4.9, 9.3), (17.7, 9.3)])
    ax.text(15.8, 9.4, "Сообщение об ошибке", ha="center", va="bottom", fontsize=8.5)

    draw_arrow(ax, [(16.3, 2.95), (17.7, 2.95)])
    ax.text(17.0, 3.05, "Файл .srt\nи текст", ha="center", va="bottom", fontsize=8.5)

    draw_arrow(ax, [(16.3, 2.25), (17.7, 2.25)])
    ax.text(17.0, 2.12, "Запись в\nжурнал логов", ha="center", va="top", fontsize=8.5)

    # Управление (сверху)
    draw_arrow(ax, [(2.6, 11.1), (2.6, 9.7)])
    ax.text(2.6, 11.2, "Правила\nвалидации", ha="center", va="bottom", fontsize=8.5)

    # Параметры конфигурации разветвляются на A1 и A3
    ax.plot([4.0, 4.0], [11.1, 10.4], color="black", lw=1.2)
    draw_arrow(ax, [(4.0, 10.4), (4.0, 9.7)])
    draw_arrow(ax, [(4.0, 10.4), (10.95, 10.4), (10.95, 5.5)])
    ax.text(4.0, 11.2, "Параметры конфигурации\n(модель, язык)", ha="center", va="bottom", fontsize=8.5)

    draw_arrow(ax, [(7.15, 8.6), (7.15, 7.6)])
    ax.text(7.15, 8.7, "Требования к аудио\n(16 кГц, моно, WAV)", ha="center", va="bottom", fontsize=8.5)

    draw_arrow(ax, [(14.75, 4.5), (14.75, 3.4)])
    ax.text(14.75, 4.6, "Спецификация\nформата .srt", ha="center", va="bottom", fontsize=8.5)

    # Механизмы (снизу)
    mechs = [
        (3.35, 8.2, "Пользователь и FastAPI"),
        (7.15, 6.1, "Утилита FFmpeg"),
        (10.95, 4.0, "Нейросеть Whisper"),
        (14.75, 1.9, "FastAPI и Streamlit"),
    ]
    for mx, by, label in mechs:
        draw_arrow(ax, [(mx, 0.85), (mx, by)])
        ax.text(mx, 0.72, label, ha="center", va="top", fontsize=8.5)

    ax.text(9.0, 0.15, "Уровень: A0   |   Декомпозиция процесса генерации субтитров к записям вебинаров", ha="center", fontsize=9, color="#333333")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "idef0_A0.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    build_a_minus_0()
    build_a0()
    print("Готово: reports/idef0_A_minus_0.png и reports/idef0_A0.png")
