from rest_framework import serializers

from apps.categories.models import KategoriObat
from apps.suppliers.models import Supplier

from .models import Obat


class ObatSerializer(serializers.ModelSerializer):
    kategori_nama = serializers.CharField(source="kategori.nama_kategori", read_only=True)
    supplier_nama = serializers.CharField(
        source="supplier_utama.nama_supplier", read_only=True, default=None
    )
    kategori = serializers.PrimaryKeyRelatedField(queryset=KategoriObat.objects.all())
    supplier_utama = serializers.PrimaryKeyRelatedField(
        queryset=Supplier.objects.all(), allow_null=True, required=False
    )

    class Meta:
        model = Obat
        fields = [
            "id",
            "kode_obat",
            "nama_obat",
            "kategori",
            "kategori_nama",
            "supplier_utama",
            "supplier_nama",
            "satuan",
            "harga_beli",
            "harga_jual",
            "deskripsi",
            "tanggal_kadaluarsa",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
