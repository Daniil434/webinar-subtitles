# Сервис автоматической генерации субтитров к записям вебинаров

Прототип прикладной интеллектуальной системы для автоматического распознавания русской речи и формирования синхронизированных субтитров в формате `.srt` с использованием моделей семейства OpenAI Whisper.

## Структура репозитория

```text
├── archive_golos/          # Архив экспериментов на датасете SberDevices Golos (n=750)
│   ├── reference/          # Эталонные транскрипции (val.jsonl, test.jsonl)
│   └── reports/            # JSON-отчёты и графики EDA по корпусу Golos
├── data/
│   ├── raw/                # Локальные аудиофайлы (исключены из Git)
│   └── reference/          # Эталонные транскрипции основного корпуса RuLibriSpeech (n=120)
├── models/                 # Веса модели Vosk для baseline (исключены из Git)
├── reports/                # Итоговые JSON-отчёты метрик (WER, CER, RTF) и графики EDA
├── scripts/
│   ├── prepare_dataset.py  # Выгрузка и фильтрация открытых датасетов
│   ├── eda_dataset.py      # Расчёт статистик и «паспорта» выборки
│   ├── plot_eda.py         # Генерация гистограмм длительности и числа слов
│   └── evaluate.py         # Сравнительная оценка Whisper и Vosk, замер RAM и подгрупп
├── src/
│   ├── transcribe.py       # Ядро транскрибации (Whisper) и генератор формата .srt
│   ├── baseline_vosk.py    # Базовое решение (baseline) на базе Vosk
│   ├── api.py              # REST API на базе FastAPI (/transcribe, /health)
│   └── ui.py               # Веб-интерфейс пользователя на базе Streamlit
├── Dockerfile              # Конфигурация сборки образа приложения
├── docker-compose.yml      # Оркестрация сервисов API и UI
└── requirements.txt        # Зависимости Python
```

## Инструкция по запуску

### Вариант 1. Локальный запуск (Python 3.11+)

1. Установите системную утилиту `ffmpeg` и создайте виртуальное окружение:
```bash
sudo apt update && sudo apt install -y ffmpeg python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Запустите REST API (в первом терминале):
```bash
uvicorn src.api:app --host 127.0.0.1 --port 8000
```
Документация Swagger доступна по адресу: `http://127.0.0.1:8000/docs`.

3. Запустите веб-интерфейс (во втором терминале):
```bash
streamlit run src/ui.py
```
Интерфейс откроется по адресу: `http://127.0.0.1:8501`.

### Вариант 2. Запуск через Docker Compose

```bash
docker compose up --build
```
