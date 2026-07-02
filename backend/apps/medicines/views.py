from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.cache_utils import CachedListMixin

from .models import Obat
from .serializers import ObatSerializer


@extend_schema_view(
    list=extend_schema(tags=["Obat"], summary="List obat (cached via Redis, read from replica)"),
    retrieve=extend_schema(tags=["Obat"], summary="Detail obat"),
    create=extend_schema(tags=["Obat"], summary="Tambah obat (write ke primary)"),
    update=extend_schema(tags=["Obat"], summary="Update obat"),
    partial_update=extend_schema(tags=["Obat"], summary="Update sebagian data obat"),
    destroy=extend_schema(tags=["Obat"], summary="Hapus obat"),
)
class ObatViewSet(CachedListMixin, viewsets.ModelViewSet):
    queryset = Obat.objects.select_related("kategori", "supplier_utama").all()
    serializer_class = ObatSerializer
    cache_key_prefix = "obat_list"
    filterset_fields = ["kategori", "supplier_utama", "is_active", "satuan"]
    search_fields = ["kode_obat", "nama_obat"]
    ordering_fields = ["nama_obat", "harga_jual", "created_at"]
