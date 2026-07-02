from django.contrib import admin

from .models import Obat


@admin.register(Obat)
class ObatAdmin(admin.ModelAdmin):
    list_display = ["id", "kode_obat", "nama_obat", "kategori", "supplier_utama", "harga_jual", "is_active"]
    search_fields = ["kode_obat", "nama_obat"]
    list_filter = ["kategori", "is_active"]
