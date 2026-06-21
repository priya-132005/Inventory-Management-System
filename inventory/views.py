from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    Warehouse,
    Product,
    Inventory,
    Transfer,
    AuditLog,
    check_low_stock
)

from .serializers import (
    WarehouseSerializer,
    ProductSerializer,
    InventorySerializer,
    TransferSerializer,
    AuditLogSerializer
)


# -------------------------
# WAREHOUSE API
# -------------------------

class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer


# -------------------------
# PRODUCT API
# -------------------------

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# -------------------------
# INVENTORY API
# -------------------------

class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer


# -------------------------
# TRANSFER API
# -------------------------

class TransferViewSet(viewsets.ModelViewSet):
    queryset = Transfer.objects.all().order_by('-created_at')
    serializer_class = TransferSerializer


# -------------------------
# AUDIT LOG API
# -------------------------

class AuditLogViewSet(viewsets.ModelViewSet):
    queryset = AuditLog.objects.all().order_by('-timestamp')
    serializer_class = AuditLogSerializer


# -------------------------
# LOW STOCK API
# -------------------------

@api_view(['GET'])
def low_stock_view(request):
    items = check_low_stock()
    serializer = InventorySerializer(items, many=True)
    return Response(serializer.data)