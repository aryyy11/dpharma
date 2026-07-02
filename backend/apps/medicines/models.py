from django.db import models

from apps.categories.models import KategoriObat
from apps.suppliers.models import Supplier


class Obat(models.Model):
    SATUAN_CHOICES = [
        ("tablet", "Tablet"),
        ("kapsul", "Kapsul"),
        ("botol", "Botol"),
        ("strip", "Strip"),
        ("box", "Box"),
        ("ampul", "Ampul"),
        ("tube", "Tube"),
    ]

    kode_obat = models.CharField(max_length=30, unique=True)
    nama_obat = models.CharField(max_length=150)
    kategori = models.ForeignKey(
        KategoriObat, on_delete=models.PROTECT, related_name="obat_list"
    )
    supplier_utama = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="obat_list"
    )
    satuan = models.CharField(max_length=20, choices=SATUAN_CHOICES, default="tablet")
    harga_beli = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    harga_jual = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deskripsi = models.TextField(blank=True, null=True)
    tanggal_kadaluarsa = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "obat"
        verbose_name = "Obat"
        verbose_name_plural = "Obat"
        ordering = ["nama_obat"]

    def __str__(self):
        return f"{self.kode_obat} - {self.nama_obat}"
