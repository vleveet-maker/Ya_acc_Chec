# Работа через GitHub

## Что остается только локально

- `config.txt`
- `proxy.txt`, `proxy.json`, `ca.crt`
- `combined.txt`, `combined_mailru.txt`
- `combined.xlsx`, `combined_mailru.xlsx`, `lnk.txt`, `lnk.xlsx`
- папки `cookies_*`, `backups/`, `system_files/`, `last_combined/`
- папка модели `vosk-model-en-us-0.22-lgraph/`
- локальные заметки, временные скрипты, архивы и `main.exe`

## Что должно храниться в GitHub

- Python-код проекта
- папка `modes/`
- папка `proxy_extension/`
- `req.txt`
- `config.example.txt`
- документация проекта

## Новый компьютер

1. Клонировать репозиторий.
2. Выполнить `.\init-local.ps1` в корне проекта.
3. Создать виртуальное окружение и установить зависимости:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r req.txt
```

4. Заполнить локальный `config.txt`.
5. При необходимости скопировать со старого компьютера `proxy.txt`, `combined.xlsx`, `combined_mailru.xlsx`, `lnk.xlsx`, cookies и папку модели Vosk.
6. Запускать `python main.py`.

## Рабочий цикл

На основном компьютере:

```powershell
git status
git add .
git commit -m "Update checker"
git push
```

На втором компьютере:

```powershell
git pull
```
