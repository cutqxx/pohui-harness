# бурмалда

Персональный ИИ-ассистент. Устройство и правила — в [AGENTS.md](AGENTS.md).

## Запуск (Windows PowerShell 7+)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env      # заполните OPENAI_API_KEY, ключи и пароль
docker compose up -d             # поднимет шлюз на http://localhost:4000

python -m burmalda cli           # консольный интерфейс
python -m burmalda telegram      # Telegram-бот (нужны TELEGRAM_BOT_TOKEN и TELEGRAM_OWNER_ID)
```

Тесты: `python -m unittest discover -s tests`
