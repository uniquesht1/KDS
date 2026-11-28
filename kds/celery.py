import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kds.settings")

app = Celery("kds")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
