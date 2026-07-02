from django.db import models


class Supplier(models.Model):
    nama_supplier = models.CharField(max_length=150)
    kontak_person = models.CharField(max_length=100, blank=True, null=True)
    telepon = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    alamat = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "suppliers"
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"
        ordering = ["nama_supplier"]

    def __str__(self):
        return self.nama_supplier
