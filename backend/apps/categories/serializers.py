from rest_framework import serializers

from .models import KategoriObat


class KategoriObatSerializer(serializers.ModelSerializer):
    class Meta:
        model = KategoriObat
        fields = ["id", "nama_kategori", "deskripsi", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
