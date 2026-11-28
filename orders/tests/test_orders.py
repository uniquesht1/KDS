from decimal import Decimal
from unittest.mock import patch
import pandas as pd
import pytest
from rest_framework.test import APIClient
from orders.escpos import ESC_INIT, GS_CUT, build_escpos_receipt
from orders.models import Order
from orders.tasks import export_daily_settlement_report


@pytest.mark.django_db(transaction=True)
def test_idempotent_order_creation():
    client = APIClient()
    payload = {
        "idempotency_key": "ord-001",
        "branch": "pulchowk",
        "items": [{"name": "Momo", "qty": 2, "price": 200}],
        "total_npr": "400.00",
    }
    with patch("orders.views.publish_kitchen_print_job.delay") as mock_delay:
        r1 = client.post("/api/orders/", payload, format="json")
        r2 = client.post("/api/orders/", payload, format="json")

    assert r1.status_code == 201
    assert r2.status_code == 200
    assert r1.data["id"] == r2.data["id"]
    assert Order.objects.count() == 1
    mock_delay.assert_called_once()


@pytest.mark.django_db
def test_escpos_receipt_bytes():
    order = Order.objects.create(
        idempotency_key="ord-002",
        branch="pulchowk",
        items=[{"name": "Thukpa", "qty": 1, "price": 250}],
        total_npr=Decimal("250.00"),
    )
    raw = build_escpos_receipt(order)
    assert raw.startswith(ESC_INIT)
    assert raw.endswith(GS_CUT)
    assert b"Thukpa" in raw
    assert b"250.00" in raw


@pytest.mark.django_db
def test_pandas_csv_and_xlsx_export(tmp_path):
    Order.objects.create(
        idempotency_key="ord-003",
        branch="pulchowk",
        items=[{"name": "Chowmein", "qty": 1, "price": 180}],
        total_npr=Decimal("180.00"),
    )
    res = export_daily_settlement_report(str(tmp_path))
    assert res["rows"] == 1
    df_csv = pd.read_csv(res["csv"])
    df_xlsx = pd.read_excel(res["xlsx"])
    assert len(df_csv) == 1
    assert float(df_xlsx.loc[0, "total_npr"]) == 180.0
