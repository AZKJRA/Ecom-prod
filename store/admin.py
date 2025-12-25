from django.contrib import admin
from .models import Product, Order, Shipment

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock", "created_at")
    search_fields = ("name",)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity", "total_price", "customer_name", "customer_phone", "status", "created_at")
    list_filter = ("status", "created_at")

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "unit_price", "quantity", "total_price", "ordered_at")
