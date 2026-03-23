from django.contrib import admin
from .models import User, ProductCategory, Product, Inventory, InventoryMovement
from django.core.exceptions import ValidationError
from import_export.admin import ImportExportModelAdmin
from .resources import UserResources

class AddProduct(admin.StackedInline):
    model = Product
    extra = 1

class AddInventoryMovement(admin.StackedInline):
    model = InventoryMovement
    extra = 1

class AddInventory(admin.StackedInline):
    model = Inventory
    extra = 1

@admin.register(User)
class UserAdmin(ImportExportModelAdmin):
    list_display = ('id', 'username', 'role') # Убраны created_at
    list_filter = ('role',)
    search_fields = ('username',)

@admin.register(ProductCategory)
class ProductCategoryAdmin(ImportExportModelAdmin):
    list_display = ('id', 'name', 'description') # Убраны created_at
    list_filter = ('name', )
    search_fields = ('name',)
    inlines = [AddProduct]

@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    list_display = ('id', 'name', 'sku', 'category', 'unit_of_measure')
    search_fields = ('name', 'sku')
    list_filter = ('category', 'name')
    inlines = [AddInventory]

@admin.register(Inventory)
class InventoryAdmin(ImportExportModelAdmin):
    list_display = ('id', 'product', 'quantity_on_hand', 'reorder_level', 'last_counted_at') # Поля из модели Inventory
    search_fields = ('product__sku', )
    list_filter = ('product__name', 'product__sku', 'product__category')
    inlines = [AddInventoryMovement]

@admin.register(InventoryMovement)
class InventoryMovementAdmin(ImportExportModelAdmin):
    list_display = ('id', 'inventory_item', 'movement_type', 'quantity_change', 'movement_date', 'user', 'is_processed', 'notes')
    search_fields = ('inventory_item__product__sku', 'inventory_item__product__name')
    list_filter = ('movement_type', 'movement_date', 'user', 'inventory_item__product__sku', 'inventory_item__product__category', 'is_processed')

    def apply_selected_movements(self, request, queryset):
        """
        Применяет выбранные движения, вызывая метод apply_movements для каждого объекта.
        """
        updated_count = 0
        errors = []
        for movement in queryset:
            try:
                movement.apply_movements()
                updated_count += 1
            except ValidationError as e:
                errors.append(f"Движение {movement.id}: {e}") # Сохраняем ошибки для отображения

        if updated_count:
            self.message_user(request, f"Успешно применено {updated_count} движений.")
        if errors:
            for error in errors:
                self.message_user(request, error)

    apply_selected_movements.short_description = "Применить выбранные движения"

    actions = [apply_selected_movements]