"""Генератор UML Use Case диаграммы для Лабораторной работы №2."""

from pathlib import Path
import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_DIR = Path("reports")
OUT_DIR.mkdir(exist_ok=True)


def draw_actor(ax, x: float, y: float, name: str, italic: bool = False) -> None:
    """Рисует стандартного человечка UML с подписью снизу."""
    head = patches.Circle((x, y + 0.45), 0.16, fill=False, edgecolor="black", lw=1.4, zorder=4)
    ax.add_patch(head)
    ax.plot([x, x], [y + 0.29, y - 0.12], color="black", lw=1.4, zorder=4)
    ax.plot([x - 0.25, x + 0.25], [y + 0.14, y + 0.14], color="black", lw=1.4, zorder=4)
    ax.plot([x, x - 0.2], [y - 0.12, y - 0.45], color="black", lw=1.4, zorder=4)
    ax.plot([x, x + 0.2], [y - 0.12, y - 0.45], color="black", lw=1.4, zorder=4)
    ax.text(
        x,
        y - 0.56,
        name,
        ha="center",
        va="top",
        fontsize=8.5,
        fontweight="bold",
        style="italic" if italic else "normal",
        )


def draw_usecase(ax, x: float, y: float, w: float, h: float, text: str) -> None:
    """Рисует эллипс варианта использования UML."""
    ell = patches.Ellipse(
        (x, y),
        w,
        h,
        facecolor="#F8FAFC",
        edgecolor="black",
        lw=1.3,
        zorder=3,
    )
    ax.add_patch(ell)
    ax.text(x, y, text, ha="center", va="center", fontsize=8.3, zorder=4)


def draw_generalization(ax, start: tuple[float, float], end: tuple[float, float]) -> None:
    """Рисует стрелку обобщения (наследования) с полым треугольником."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.9,head_width=0.55",
            facecolor="white",
            edgecolor="black",
            lw=1.3,
        ),
        zorder=3,
    )


def draw_dependency(
        ax,
        start: tuple[float, float],
        end: tuple[float, float],
        stereotype: str,
        offset: tuple[float, float] = (0.0, 0.14),
) -> None:
    """Рисует пунктирную стрелку <<include>> или <<extend>>."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(
            arrowstyle="->,head_length=0.7,head_width=0.4",
            linestyle="--",
            color="black",
            lw=1.1,
        ),
        zorder=3,
    )
    mx = (start[0] + end[0]) / 2 + offset[0]
    my = (start[1] + end[1]) / 2 + offset[1]
    ax.text(mx, my, f"«{stereotype}»", ha="center", va="center", fontsize=7.8, style="italic")


def build_usecase() -> None:
    """Строит и сохраняет диаграмму вариантов использования в reports/uml_usecase.png."""
    fig, ax = plt.subplots(figsize=(14.5, 9.5), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis("off")

    # Граница субъекта (система)
    sys_box = patches.Rectangle(
        (4.6, 0.7),
        10.7,
        9.7,
        fill=False,
        edgecolor="black",
        lw=1.6,
        zorder=2,
    )
    ax.add_patch(sys_box)
    ax.text(
        9.95,
        10.12,
        "«система»\nСервис генерации субтитров к вебинарам",
        ha="center",
        va="top",
        fontsize=10,
        fontweight="bold",
    )

    # Актёры (слева) и их иерархия
    draw_actor(ax, 1.1, 5.5, "Пользователь", italic=True)
    draw_actor(ax, 3.2, 8.7, "Слушатель /\nПреподаватель")
    draw_actor(ax, 3.2, 5.5, "Внешний клиент\nAPI")
    draw_actor(ax, 3.2, 2.2, "Администратор\nсистемы")

    # Связи обобщения (Generalization)
    draw_generalization(ax, (2.75, 8.5), (1.45, 6.15))
    draw_generalization(ax, (2.65, 5.5), (1.5, 5.5))
    draw_generalization(ax, (2.75, 2.4), (1.45, 4.75))

    # Публичные прецеденты (сверху)
    draw_usecase(ax, 7.1, 9.1, 3.2, 0.85, "Проверить состояние\nсервиса (Health Check)")
    draw_usecase(ax, 11.4, 9.1, 3.3, 0.85, "Просмотреть документацию\nOpenAPI (Swagger)")

    # Ассоциации базового актёра с публичными прецедентами
    ax.plot([1.35, 5.5], [6.0, 9.1], color="black", lw=1.1)
    ax.plot([1.4, 9.75], [5.85, 9.1], color="black", lw=1.1)

    # Прецеденты Слушателя / Преподавателя
    draw_usecase(ax, 7.2, 7.4, 3.3, 0.9, "Сгенерировать субтитры\nк вебинару")
    draw_usecase(ax, 7.2, 6.0, 3.1, 0.8, "Скачать файл\nсубтитров .srt")

    draw_usecase(ax, 12.7, 7.8, 3.2, 0.8, "Выбрать модель\nи язык распознавания")
    draw_usecase(ax, 12.7, 6.6, 3.1, 0.8, "Загрузить\nмедиафайл")
    draw_usecase(ax, 12.7, 5.4, 3.2, 0.8, "Обработать ошибку\nвалидации")

    ax.plot([3.6, 5.55], [8.7, 7.45], color="black", lw=1.2)
    ax.plot([3.6, 5.65], [8.55, 6.05], color="black", lw=1.2)

    # Общий включаемый прецедент распознавания
    draw_usecase(ax, 12.5, 4.0, 3.4, 0.9, "Распознать речь\nи сформировать .srt")

    # Прецедент Внешнего клиента API
    draw_usecase(ax, 7.2, 4.3, 3.3, 0.9, "Отправить POST-запрос\n/transcribe")
    ax.plot([3.65, 5.55], [5.5, 4.35], color="black", lw=1.2)

    # Прецеденты Администратора
    draw_usecase(ax, 7.3, 2.5, 3.3, 0.85, "Просмотреть журнал\nтелеметрии запросов")
    draw_usecase(ax, 7.3, 1.35, 3.3, 0.85, "Управлять контейнерами\nи кэшем моделей")
    ax.plot([3.65, 5.65], [2.25, 2.5], color="black", lw=1.2)
    ax.plot([3.65, 5.65], [2.1, 1.35], color="black", lw=1.2)

    # Отношения include / extend
    draw_dependency(ax, (11.1, 7.8), (8.85, 7.55), "extend", offset=(0.0, 0.22))
    draw_dependency(ax, (8.85, 7.35), (11.15, 6.65), "include", offset=(0.0, 0.18))
    draw_dependency(ax, (11.1, 5.5), (8.75, 7.1), "extend", offset=(-0.35, -0.22))
    draw_dependency(ax, (8.6, 7.05), (11.0, 4.3), "include", offset=(-0.45, -0.15))
    draw_dependency(ax, (8.85, 4.25), (10.8, 4.05), "include", offset=(0.0, 0.18))

    plt.tight_layout()
    plt.savefig(OUT_DIR / "uml_usecase.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    build_usecase()
    print("Готово: reports/uml_usecase.png")
