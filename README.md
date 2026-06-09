# Karting Pro

Настольное приложение для бронирования заездов на картинге (Python + CustomTkinter + SQLite).

## Требования

- Python **3.10+**
- pip

## Установка на новом компьютере

```bash
git clone https://github.com/Oleg567VS/karting.git
cd karting

# Виртуальное окружение (рекомендуется)
python3 -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

## Запуск

```bash
python main.py
```

При первом запуске создаётся файл базы `karting.db` рядом с проектом.

**Админ по умолчанию:** `admin@karting.local` / `admin`

## Если интерфейс «дёргается» после клонирования

1. Удалите старый кэш Python (если попал из другой машины):
   ```bash
   find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
   ```
2. Переустановите зависимости в чистом `.venv` (см. выше).
3. Не копируйте папку `__pycache__` и `.venv` — только исходники через Git.

## Что хранится в Git

- Исходный код (`.py`)
- `karting.db` — база с данными (можно удалить для «чистого» старта)

## Структура

- `main.py` — запуск и навигация
- `database.py` — SQLite
- `config.py` — настройки и справочники
- `pages/` — экраны приложения
