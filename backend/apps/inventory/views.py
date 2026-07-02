from django.core.cache import cache
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cache_utils import CachedListMixin

from .models import StokObat, TransaksiStok
from .serializers import (
    ObatKeluarSerializer,
    ObatMasukSerializer,
    StokObatSerializer,
    TransaksiStokSerializer,
)


def _invalidate_inventory_cache():
    for prefix in ("stok_obat_list", "transaksi_stok_list"):
        try:
            cache.delete_pattern(f"{prefix}:*")
        except AttributeError:
            cache.clear()


@extend_schema(
    tags=["Inventory - Obat Masuk"],
    summary="Mencatat obat masuk dari supplier",
    request=ObatMasukSerializer,
    responses={201: TransaksiStokSerializer},
)
class ObatMasukView(APIView):
    """POST: mencatat penerimaan obat dari supplier dan menambah stok (write ke primary)."""

    def post(self, request):
        serializer = ObatMasukSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        trx = serializer.save()

        _invalidate_inventory_cache()

        output = TransaksiStokSerializer(trx)
        return Response(output.data, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=["Inventory - Obat Keluar"],
    summary="Mencatat obat keluar untuk penjualan",
    request=ObatKeluarSerializer,
    responses={201: TransaksiStokSerializer},
)
class ObatKeluarView(APIView):
    """POST: mencatat penjualan obat dan mengurangi stok (write ke primary)."""

    def post(self, request):
        serializer = ObatKeluarSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        trx = serializer.save()

        _invalidate_inventory_cache()

        output = TransaksiStokSerializer(trx)
        return Response(output.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    list=extend_schema(
        tags=["Inventory - Stok"],
        summary="Melihat stok obat saat ini (cached via Redis, read dari replica)",
    ),
    retrieve=extend_schema(tags=["Inventory - Stok"], summary="Detail stok satu obat"),
)
class StokObatViewSet(CachedListMixin, viewsets.ReadOnlyModelViewSet):
    queryset = StokObat.objects.select_related("obat", "obat__kategori").all()
    serializer_class = StokObatSerializer
    cache_key_prefix = "stok_obat_list"
    filterset_fields = ["obat"]
    search_fields = ["obat__nama_obat", "obat__kode_obat"]
    ordering_fields = ["jumlah_stok", "updated_at"]


@extend_schema_view(
    list=extend_schema(
        tags=["Inventory - Riwayat Transaksi"],
        summary="Melihat riwayat transaksi stok (cached via Redis, read dari replica)",
    ),
    retrieve=extend_schema(tags=["Inventory - Riwayat Transaksi"], summary="Detail satu transaksi stok"),
)
class TransaksiStokViewSet(CachedListMixin, viewsets.ReadOnlyModelViewSet):
    queryset = TransaksiStok.objects.select_related("obat", "supplier", "dicatat_oleh").all()
    serializer_class = TransaksiStokSerializer
    cache_key_prefix = "transaksi_stok_list"
    filterset_fields = ["obat", "jenis_transaksi", "supplier"]
    search_fields = ["obat__nama_obat", "nomor_referensi"]
    ordering_fields = ["created_at", "jumlah"]
