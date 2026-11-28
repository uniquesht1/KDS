from rest_framework import serializers
from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["id", "idempotency_key", "branch", "items", "total_npr", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]
