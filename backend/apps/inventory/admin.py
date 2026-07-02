from django.contrib import admin

from .models import StokObat, TransaksiStok


@admin.register(StokObat)
class StokObatAdmin(admin.ModelAdmin):
    list_display = ["id", "obat", "jumlah_stok", "updated_at"]
    search_fields = ["obat__nama_obat", "obat__kode_obat"]


@admin.register(TransaksiStok)
class TransaksiStokAdmin(admin.ModelAdmin):
    list_display = ["id", "obat", "jenis_transaksi", "jumlah", "stok_sebelum", "stok_sesudah", "created_at"]
    list_filter = ["jenis_transaksi"]
    search_fields = ["obat__nama_obat", "nomor_referensi"]
