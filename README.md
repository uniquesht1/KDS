# KDS-Dispatch — Real-Time Kitchen Order & Settlement Service

A lightweight Django 5 service for restaurant/POS order dispatch and automated daily settlement reporting:
- **Django 5 + DRF + Atomic Idempotent Order API** (`POST /api/orders/`)
- **Django Channels WebSockets** (`ws/kds/<branch>/`)
- **Celery + Redis + `django-celery-beat`** scheduled tasks
- **Pandas + `openpyxl`** `.csv` and `.xlsx` settlement export
- **MQTT + ESC/POS** thermal printer byte-stream dispatch (`kitchen/<branch>/printer`)
- **`pre-commit` + `ruff`** automated linting & formatting

## Quick Start (10 Minutes)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1. Run tests immediately (no Docker needed)
pytest

# 2. Start Redis + Mosquitto MQTT
docker compose up -d

# 3. Migrate & run Django ASGI + Celery worker + Beat
python manage.py migrate
daphne -p 8000 kds.asgi:application
celery -A kds worker -l info --pool=solo
celery -A kds beat -l info
```

## Architecture Notes
1. **Celery vs. `django-celery-beat`:** Workers execute tasks pulled from Redis/RabbitMQ; Beat is the single scheduler process that enqueues periodic tasks on a cron/interval (`DatabaseScheduler`). Use `transaction.on_commit()` before `.delay()` so workers never read uncommitted DB rows.
2. **RabbitMQ vs. Kafka:** RabbitMQ is a push-based message broker (deletes after `ack`, great for Celery task queues & complex routing). Kafka is a partitioned, append-only commit log (consumers track offsets and can replay events, great for high-throughput event streaming & audit trails).
3. **MQTT + ESC/POS:** ESC/POS is a raw byte-command protocol (`\x1b@` init, `\x1dV\x00` cut) for thermal printers; MQTT (`QoS 1` at-least-once) routes those bytes to `kitchen/<branch>/printer` topics reliably over unreliable store Wi-Fi.
4. **FCM (`firebase-admin`):** Dispatch `messaging.send(messaging.Message(notification=..., data=..., token=device_token))` inside a Celery task so HTTP responses stay fast.
