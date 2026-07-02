from django.db import models


class KategoriObat(models.Model):
    nama_kategori = models.CharField(max_length=100, unique=True)
    deskripsi = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "kategori_obat"
        verbose_name = "Kategori Obat"
        verbose_name_plural = "Kategori Obat"
        ordering = ["nama_kategori"]

    def __str__(self):
        return self.nama_kategori
