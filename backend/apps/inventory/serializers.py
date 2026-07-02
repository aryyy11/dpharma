from django.db import transaction
from rest_framework import serializers

from apps.medicines.models import Obat
from apps.suppliers.models import Supplier

from .models import StokObat, TransaksiStok


# ==========================================================
# READ serializers (used for GET /stock/ and GET /transactions/)
# ==========================================================
class StokObatSerializer(serializers.ModelSerializer):
    kode_obat = serializers.CharField(source="obat.kode_obat", read_only=True)
    nama_obat = serializers.CharField(source="obat.nama_obat", read_only=True)
    satuan = serializers.CharField(source="obat.satuan", read_only=True)
    kategori = serializers.CharField(source="obat.kategori.nama_kategori", read_only=True)

    class Meta:
        model = StokObat
        fields = ["id", "obat", "kode_obat", "nama_obat", "kategori", "satuan", "jumlah_stok", "updated_at"]
        read_only_fields = fields


class TransaksiStokSerializer(serializers.ModelSerializer):
    nama_obat = serializers.CharField(source="obat.nama_obat", read_only=True)
    kode_obat = serializers.CharField(source="obat.kode_obat", read_only=True)
    nama_supplier = serializers.CharField(source="supplier.nama_supplier", read_only=True, default=None)
    dicatat_oleh_username = serializers.CharField(source="dicatat_oleh.username", read_only=True, default=None)

    class Meta:
        model = TransaksiStok
        fields = [
            "id",
            "obat",
            "kode_obat",
            "nama_obat",
            "jenis_transaksi",
            "jumlah",
            "supplier",
            "nama_supplier",
            "harga_satuan",
            "nomor_referensi",
            "keterangan",
            "stok_sebelum",
            "stok_sesudah",
            "dicatat_oleh_username",
            "created_at",
        ]
        read_only_fields = fields


# ==========================================================
# WRITE serializers (business logic: stock in / stock out)
# ==========================================================
class ObatMasukSerializer(serializers.Serializer):
    """Mencatat obat masuk dari supplier -> menambah stok."""

    obat = serializers.PrimaryKeyRelatedField(queryset=Obat.objects.all())
    supplier = serializers.PrimaryKeyRelatedField(queryset=Supplier.objects.all())
    jumlah = serializers.IntegerField(min_value=1)
    harga_satuan = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    nomor_referensi = serializers.CharField(max_length=50, required=False, allow_blank=True)
    keterangan = serializers.CharField(required=False, allow_blank=True)

    def create(self, validated_data):
        request = self.context["request"]

        with transaction.atomic(using="default"):
            # Lock the stock row on PRIMARY to avoid race conditions
            # between concurrent stock-in requests for the same obat.
            stok, _ = StokObat.objects.using("default").select_for_update().get_or_create(
                obat=validated_data["obat"], defaults={"jumlah_stok": 0}
            )

            stok_sebelum = stok.jumlah_stok
            stok.jumlah_stok = stok.jumlah_stok + validated_data["jumlah"]
            stok.save(using="default")

            trx = TransaksiStok.objects.using("default").create(
                obat=validated_data["obat"],
                jenis_transaksi=TransaksiStok.JENIS_MASUK,
                jumlah=validated_data["jumlah"],
                supplier=validated_data["supplier"],
                harga_satuan=validated_data.get("harga_satuan"),
                nomor_referensi=validated_data.get("nomor_referensi", ""),
                keterangan=validated_data.get("keterangan", ""),
                stok_sebelum=stok_sebelum,
                stok_sesudah=stok.jumlah_stok,
                dicatat_oleh=request.user,
            )
        return trx


class ObatKeluarSerializer(serializers.Serializer):
    """Mencatat obat keluar untuk penjualan -> mengurangi stok."""

    obat = serializers.PrimaryKeyRelatedField(queryset=Obat.objects.all())
    jumlah = serializers.IntegerField(min_value=1)
    nomor_referensi = serializers.CharField(max_length=50, required=False, allow_blank=True)
    keterangan = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        obat = attrs["obat"]
        jumlah = attrs["jumlah"]

        stok = StokObat.objects.using("default").filter(obat=obat).first()
        current_qty = stok.jumlah_stok if stok else 0

        if current_qty < jumlah:
            raise serializers.ValidationError(
                {
                    "jumlah": (
                        f"Stok tidak mencukupi. Stok tersedia: {current_qty} "
                        f"{obat.satuan}, diminta: {jumlah} {obat.satuan}."
                    )
                }
            )
        return attrs

    def create(self, validated_data):
        request = self.context["request"]

        with transaction.atomic(using="default"):
            stok = StokObat.objects.using("default").select_for_update().get(
                obat=validated_data["obat"]
            )

            if stok.jumlah_stok < validated_data["jumlah"]:
                raise serializers.ValidationError(
                    {"jumlah": "Stok tidak mencukupi (berubah saat transaksi diproses)."}
                )

            stok_sebelum = stok.jumlah_stok
            stok.jumlah_stok = stok.jumlah_stok - validated_data["jumlah"]
            stok.save(using="default")

            trx = TransaksiStok.objects.using("default").create(
                obat=validated_data["obat"],
                jenis_transaksi=TransaksiStok.JENIS_KELUAR,
                jumlah=validated_data["jumlah"],
                supplier=None,
                nomor_referensi=validated_data.get("nomor_referensi", ""),
                keterangan=validated_data.get("keterangan", ""),
                stok_sebelum=stok_sebelum,
                stok_sesudah=stok.jumlah_stok,
                dicatat_oleh=request.user,
            )
        return trx
