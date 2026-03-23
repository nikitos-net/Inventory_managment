from import_export import resources
from .models import *

class UserResources(resources.ModelResource):
    class Meta:
        model = User
        fields = ('id', 'username', 'role')
        export_order = fields

class ProductCategoryResources(resources.ModelResource):
    class Meta:
        model = ProductCategory
        fields = ('id', 'name', 'description')
        export_order = fields

class ProductResources(resources.ModelResource):
    class Meta:
        model = Product
        fields = ('id', 'name', 'descriotion', 'sku', 'category', 'unit_of_measure')
        export_order = fields

class InventoryResouces(resources.ModelResource):
    class Meta:
        model = Inventory
        fields = ('id', 'product', "quantity_on_hand", 'reorder_level', 'last_counted_at')
        export_order = fields

class InventoryMovementResources(resources.ModelResource):
    class Meta:
        model = InventoryMovement
        fields = ('id', 'inventory_item', 'movement_type', 'quantity_change', 'movement_date', 'user', 'is_processed', 'notes')
        export_order = fields
