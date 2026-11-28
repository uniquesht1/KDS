import logging
from pathlib import Path
import pandas as pd
import paho.mqtt.publish as mqtt_publish
from celery import shared_task
from django.conf import settings
from .escpos import build_escpos_receipt
from .models import Order

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def publish_kitchen_print_job(self, order_id: int) -> str:
    """Build ESC/POS bytes for an Order and publish via MQTT (QoS 1)."""
    order = Order.objects.get(pk=order_id)
    payload = build_escpos_receipt(order)
    topic = f"kitchen/{order.branch}/printer"
    try:
        mqtt_publish.single(
            topic,
            payload=payload,
            qos=1,
            hostname=settings.MQTT_HOST,
            port=settings.MQTT_PORT,
        )
        return f"published {len(payload)} bytes to {topic}"
    except Exception as exc:
        logger.warning("MQTT publish failed (%s), retrying...", exc)
        raise self.retry(exc=exc)


@shared_task
def export_daily_settlement_report(output_dir: str | None = None) -> dict:
    """Aggregate orders with Pandas and export CSV + Excel (.xlsx)."""
    out = Path(output_dir or settings.REPORTS_DIR)
    out.mkdir(parents=True, exist_ok=True)

    rows = list(
        Order.objects.values("id", "branch", "status", "total_npr", "created_at")
    )
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=["id", "branch", "status", "total_npr", "created_at"])
    else:
        df["total_npr"] = df["total_npr"].astype(float)
        df["created_at"] = df["created_at"].astype(str)

    csv_path = out / "daily_orders.csv"
    xlsx_path = out / "daily_orders.xlsx"
    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False, engine="openpyxl")
    return {"rows": len(df), "csv": str(csv_path), "xlsx": str(xlsx_path)}
