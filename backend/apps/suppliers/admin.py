from django.contrib import admin

from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["id", "nama_supplier", "telepon", "email", "is_active"]
    search_fields = ["nama_supplier", "email"]
    list_filter = ["is_active"]
