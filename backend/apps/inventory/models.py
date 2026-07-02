from django.conf import settings
from django.db import models

from apps.medicines.models import Obat
from apps.suppliers.models import Supplier


class StokObat(models.Model):
    """Current stock quantity per medicine (one row per Obat)."""

    obat = models.OneToOneField(Obat, on_delete=models.CASCADE, related_name="stok")
    jumlah_stok = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "stok_obat"
        verbose_name = "Stok Obat"
        verbose_name_plural = "Stok Obat"

    def __str__(self):
        return f"{self.obat.nama_obat}: {self.jumlah_stok} {self.obat.satuan}"


class TransaksiStok(models.Model):
    """
    Immutable ledger of every stock movement (IN from supplier / OUT for
    sales). This is the single source of truth used to reconstruct /
    audit stock history. StokObat.jumlah_stok is a denormalized,
    continuously-updated running total for fast reads.
    """

    JENIS_MASUK = "masuk"
    JENIS_KELUAR = "keluar"
    JENIS_CHOICES = [
        (JENIS_MASUK, "Obat Masuk (dari Supplier)"),
        (JENIS_KELUAR, "Obat Keluar (Penjualan)"),
    ]

    obat = models.ForeignKey(Obat, on_delete=models.PROTECT, related_name="transaksi")
    jenis_transaksi = models.CharField(max_length=10, choices=JENIS_CHOICES)
    jumlah = models.PositiveIntegerField()
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="transaksi"
    )
    harga_satuan = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    nomor_referensi = models.CharField(max_length=50, blank=True, null=True)
    keterangan = models.TextField(blank=True, null=True)
    stok_sebelum = models.PositiveIntegerField()
    stok_sesudah = models.PositiveIntegerField()
    dicatat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="transaksi_stok"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "transaksi_stok"
        verbose_name = "Transaksi Stok"
        verbose_name_plural = "Riwayat Transaksi Stok"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.jenis_transaksi}] {self.obat.nama_obat} x{self.jumlah}"
