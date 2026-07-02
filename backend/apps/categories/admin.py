from django.contrib import admin

from .models import KategoriObat


@admin.register(KategoriObat)
class KategoriObatAdmin(admin.ModelAdmin):
    list_display = ["id", "nama_kategori", "created_at"]
    search_fields = ["nama_kategori"]
