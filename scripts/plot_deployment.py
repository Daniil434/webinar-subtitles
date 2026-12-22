"""Генератор комплексной диаграммы компонентов и развёртывания UML (ЛР №3)."""

from pathlib import Path
import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_DIR = Path("reports")
OUT_DIR.mkdir(exist_ok=True)


def draw_node_3d(
        ax,
        x: float,
        y: float,
        w: float,
        h: float,
        stereotype: str,
        title: str,
        bg: str = "#F8FAFC",
        depth: float = 0.28,
) -> None:
    """Рисует трёхмерный куб узла UML (device или executionEnvironment)."""
    front = patches.Rectangle((x, y), w, h, facecolor=bg, edgecolor="black", lw=1.4, zorder=2)
    top = patches.Polygon(
        [(x, y + h), (x + depth, y + h + depth), (x + w + depth, y + h + depth), (x + w, y + h)],
        closed=True,
        facecolor="#E2E8F0",
        edgecolor="black",
        lw=1.4,
        zorder=2,
    )
    right = patches.Polygon(
        [(x + w, y), (x + w + depth, y + depth), (x + w + depth, y + h + depth), (x + w, y + h)],
        closed=True,
        facecolor="#CBD5E1",
        edgecolor="black",
        lw=1.4,
        zorder=2,
    )
    ax.add_patch(front)
    ax.add_patch(top)
    ax.add_patch(right)
    ax.text(
        x + w / 2,
        y + h - 0.16,
        f"«{stereotype}»\n{title}",
        ha="center",
        va="top",
        fontsize=8.8,
        fontweight="bold",
        zorder=5,
        )


def draw_component(ax, x: float, y: float, w: float, h: float, name: str, bg: str = "white") -> None:
    """Рисует блок компонента UML со стандартной пиктограммой в правом верхнем углу."""
    rect = patches.Rectangle((x, y), w, h, facecolor=bg, edgecolor="black", lw=1.2, zorder=4)
    ax.add_patch(rect)
    # Иконка компонента
    ix, iy = x + w - 0.34, y + h - 0.32
    ax.add_patch(patches.Rectangle((ix, iy), 0.22, 0.22, facecolor="white", edgecolor="black", lw=0.9, zorder=5))
    ax.add_patch(patches.Rectangle((ix - 0.06, iy + 0.13), 0.11, 0.05, facecolor="white", edgecolor="black", lw=0.9, zorder=6))
    ax.add_patch(patches.Rectangle((ix - 0.06, iy + 0.04), 0.11, 0.05, facecolor="white", edgecolor="black", lw=0.9, zorder=6))

    ax.text(x + w / 2 - 0.08, y + h / 2, f"«component»\n{name}", ha="center", va="center", fontsize=8.0, fontweight="bold", zorder=5)


def draw_artifact(ax, x: float, y: float, w: float, h: float, name: str) -> None:
    """Рисует артефакт UML с пиктограммой файла."""
    rect = patches.Rectangle((x, y), w, h, facecolor="#FFFBEB", edgecolor="black", lw=1.1, zorder=4)
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h / 2, f"«artifact»\n{name}", ha="center", va="center", fontsize=7.6, zorder=5)


def draw_manifest(ax, start: tuple[float, float], end: tuple[float, float]) -> None:
    """Рисует пунктирную стрелку <<manifest>> от артефакта к компоненту."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(arrowstyle="->,head_length=0.6,head_width=0.35", linestyle="--", color="black", lw=1.0),
        zorder=5,
    )
    mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
    ax.text(mx + 0.08, my, "«manifest»", ha="left", va="center", fontsize=7.0, style="italic", zorder=6)


def draw_lollipop_link(
        ax,
        p_prov: tuple[float, float],
        p_mid: tuple[float, float],
        p_req: tuple[float, float],
        iface_name: str,
        label_offset: tuple[float, float] = (0.0, 0.2),
) -> None:
    """Рисует соединение компонентов через предоставляемый (шарик) и требуемый (гнездо) интерфейсы."""
    ax.plot([p_prov[0], p_mid[0]], [p_prov[1], p_mid[1]], color="black", lw=1.1, zorder=4)
    ax.plot([p_mid[0], p_req[0]], [p_mid[1], p_req[1]], color="black", lw=1.1, zorder=4)
    ball = patches.Circle(p_mid, 0.1, facecolor="white", edgecolor="black", lw=1.2, zorder=6)
    ax.add_patch(ball)
    ax.text(
        p_mid[0] + label_offset[0],
        p_mid[1] + label_offset[1],
        iface_name,
        ha="center",
        va="center",
        fontsize=7.4,
        zorder=6,
        )


def build_deployment() -> None:
    """Строит комплексную диаграмму развёртывания и компонентов в reports/uml_deployment.png."""
    fig, ax = plt.subplots(figsize=(15.5, 9.8), dpi=300)
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 11)
    ax.axis("off")

    # 1. Клиентский ПК
    draw_node_3d(ax, 0.4, 3.8, 3.6, 4.4, "device", "Клиентский ПК", bg="#F1F5F9")
    draw_node_3d(ax, 0.7, 4.3, 2.9, 2.9, "executionEnvironment", "Веб-браузер", bg="#FFFFFF", depth=0.18)
    draw_component(ax, 1.0, 4.7, 2.2, 1.3, "WebBrowser")

    # 2. Сервер приложений
    draw_node_3d(ax, 5.6, 0.6, 10.6, 9.6, "device", "Сервер приложений (Docker Host)", bg="#F1F5F9")

    # Контейнер UI
    draw_node_3d(ax, 6.0, 6.2, 3.8, 3.1, "executionEnvironment", "Docker: ui (Streamlit)", bg="#FFFFFF", depth=0.18)
    draw_component(ax, 6.3, 7.3, 2.4, 1.1, "WebUI")
    draw_artifact(ax, 6.5, 6.4, 2.0, 0.6, "src/ui.py")
    draw_manifest(ax, (7.5, 7.0), (7.5, 7.3))

    # Контейнер API
    draw_node_3d(ax, 10.7, 3.5, 5.0, 5.8, "executionEnvironment", "Docker: api (FastAPI + FFmpeg)", bg="#FFFFFF", depth=0.18)
    draw_component(ax, 11.0, 7.2, 2.3, 1.1, "RestAPI")
    draw_artifact(ax, 11.15, 6.3, 2.0, 0.58, "src/api.py")
    draw_manifest(ax, (12.15, 6.88), (12.15, 7.2))

    draw_component(ax, 11.0, 4.8, 2.3, 1.1, "WhisperEngine")
    draw_artifact(ax, 11.05, 3.85, 2.2, 0.58, "src/transcribe.py")
    draw_manifest(ax, (12.15, 4.43), (12.15, 4.8))

    draw_component(ax, 13.7, 5.9, 1.8, 1.1, "FFmpegDecoder")
    draw_artifact(ax, 13.75, 4.95, 1.7, 0.58, "/usr/bin/ffmpeg")
    draw_manifest(ax, (14.6, 5.53), (14.6, 5.9))

    # Хранилища (Volumes)
    draw_node_3d(ax, 6.0, 1.1, 9.7, 2.0, "executionEnvironment", "Docker Volumes / Хостовая ФС", bg="#FFFFFF", depth=0.18)
    draw_component(ax, 6.5, 1.35, 3.3, 1.0, "TelemetryLogger\n(logs/requests.jsonl)")
    draw_component(ax, 11.0, 1.35, 3.6, 1.0, "ModelCache\n(whisper_cache)")

    # Связь между устройствами (HTTP :8501)
    ax.plot([4.28, 6.0], [6.5, 7.8], color="black", lw=1.4, zorder=3)
    ax.text(5.05, 7.45, "«protocol»\nHTTP/1.1 :8501", ha="center", va="center", fontsize=8.0, fontweight="bold")

    # Интерфейс TranscribeAPI (UI -> API)
    draw_lollipop_link(ax, (11.0, 7.85), (10.1, 7.85), (8.7, 7.85), "TranscribeAPI\n(HTTP :8000)", label_offset=(0.0, 0.36))

    # Интерфейс ASR_Service (RestAPI -> WhisperEngine)
    draw_lollipop_link(ax, (11.6, 5.9), (11.6, 6.1), (11.6, 6.3), "ASR_Service", label_offset=(-0.62, 0.0))

    # Интерфейс MediaDecode (RestAPI -> FFmpegDecoder)
    draw_lollipop_link(ax, (13.7, 6.5), (13.45, 7.1), (13.3, 7.5), "MediaDecode", label_offset=(0.55, 0.22))

    # Связи с томами хранения
    ax.annotate(
        "",
        xy=(8.15, 2.35),
        xytext=(11.0, 7.35),
        arrowprops=dict(arrowstyle="->,head_length=0.6,head_width=0.35", linestyle="--", color="black", lw=1.0),
        zorder=4,
    )
    ax.text(8.9, 4.6, "«write log»\nBind Mount", ha="center", va="center", fontsize=7.5, style="italic")

    draw_lollipop_link(ax, (12.8, 2.35), (12.8, 3.1), (12.8, 3.85), "WeightsStorage\n(Docker Volume)", label_offset=(0.95, 0.0))

    plt.tight_layout()
    plt.savefig(OUT_DIR / "uml_deployment.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    build_deployment()
    print("Готово: reports/uml_deployment.png")
