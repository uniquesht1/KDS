from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Order
from .serializers import OrderSerializer
from .tasks import publish_kitchen_print_job


class OrderListCreateView(APIView):
    def get(self, request):
        orders = Order.objects.order_by("-created_at")[:50]
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        idem_key = request.data.get("idempotency_key")
        if idem_key:
            existing = Order.objects.filter(idempotency_key=idem_key).first()
            if existing:
                return Response(OrderSerializer(existing).data, status=status.HTTP_200_OK)

        ser = OrderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        with transaction.atomic():
            order = ser.save()
            transaction.on_commit(lambda: publish_kitchen_print_job.delay(order.pk))

        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"kds_{order.branch}",
                {"type": "order_event", "payload": OrderSerializer(order).data},
            )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
