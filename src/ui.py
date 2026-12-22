"""Графический веб-интерфейс пользователя на базе Streamlit для генерации субтитров."""

import os
import requests
import math
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Субтитры к вебинарам", layout="centered")
st.title("Генерация субтитров к вебинарам")

uploaded = st.file_uploader(
    "Загрузите аудио или видео",
    type=["wav", "mp3", "m4a", "ogg", "flac", "mp4", "mkv", "webm"],
)
model_name = st.selectbox(
    "Модель распознавания",
    ["medium", "small", "base", "tiny", "vosk"],
    index=0,
)
language = st.selectbox("Язык", ["ru", "en", "auto"], index=0)

if st.button("Сгенерировать субтитры"):
    if uploaded is None:
        st.warning("Сначала выберите файл.")
    else:
        with st.spinner("Идёт распознавание..."):
            try:
                resp = requests.post(
                    f"{API_URL}/transcribe",
                    files={"file": (uploaded.name, uploaded.getvalue())},
                    data={"model_name": model_name, "language": language},
                    timeout=600,
                )
            except requests.RequestException as exc:
                st.error(f"API недоступен: {exc}")
            else:
                if resp.status_code != 200:
                    detail = resp.json().get("detail", resp.text)
                    st.error(f"Ошибка ({resp.status_code}): {detail}")
                else:
                    data = resp.json()
                    conf = data.get("avg_logprob")
                    conf_pct = round(math.exp(conf) * 100, 1) if conf is not None else None
                    conf_str = f" | Уверенность модели: {conf_pct}%" if conf_pct is not None else ""
                    st.success(
                        f"Готово за {data['elapsed_sec']} с | сегментов: {data['segments_count']}{conf_str}"
                    )
                    st.text_area("Распознанный текст", data["text"], height=180)
                    st.code(data["srt"], language="text")
                    st.download_button(
                        "Скачать .srt",
                        data=data["srt"],
                        file_name=f"{uploaded.name.rsplit('.', 1)[0]}.srt",
                        mime="text/plain",
                    )
