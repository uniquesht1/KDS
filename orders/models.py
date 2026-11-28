from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PREPARING = "PREPARING", "Preparing"
        READY = "READY", "Ready"

    idempotency_key = models.CharField(max_length=64, unique=True)
    branch = models.CharField(max_length=40, default="pulchowk")
    items = models.JSONField(default=list)
    total_npr = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Order#{self.pk} ({self.branch}) - {self.status}"
