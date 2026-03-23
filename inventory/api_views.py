from rest_framework import viewsets, permissions
from .models import Product, Inventory, InventoryMovement
from .serializers import ProductSerializer, InventorySerializer, InventoryMovementSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.select_related('product').all()
    serializer_class = InventorySerializer
    permission_classes = [permissions.AllowAny]

class InventoryMovementViewSet(viewsets.ModelViewSet):
    queryset = InventoryMovement.objects.select_related('inventory_item__product', 'user').all()
    serializer_class = InventoryMovementSerializer
    permission_classes = [permissions.AllowAny]