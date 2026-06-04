from django.contrib import admin
from .models import Material, Supplier, StockEntry

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email']
    search_fields = ['name', 'phone']

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'quantity', 'unit', 'cost_per_unit', 'location']
    search_fields = ['name', 'category']
    list_filter = ['category']

@admin.register(StockEntry)
class StockEntryAdmin(admin.ModelAdmin):
    list_display = ['material', 'entry_type', 'quantity', 'date', 'created_by']
    list_filter = ['entry_type']