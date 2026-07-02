from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import viewsets

from apps.cache_utils import CachedListMixin

from .models import KategoriObat
from .serializers import KategoriObatSerializer


@extend_schema_view(
    list=extend_schema(tags=["Kategori Obat"], summary="List kategori obat (cached via Redis, read from replica)"),
    retrieve=extend_schema(tags=["Kategori Obat"], summary="Detail kategori obat"),
    create=extend_schema(tags=["Kategori Obat"], summary="Tambah kategori obat (write ke primary)"),
    update=extend_schema(tags=["Kategori Obat"], summary="Update kategori obat"),
    partial_update=extend_schema(tags=["Kategori Obat"], summary="Update sebagian kategori obat"),
    destroy=extend_schema(tags=["Kategori Obat"], summary="Hapus kategori obat"),
)
class KategoriObatViewSet(CachedListMixin, viewsets.ModelViewSet):
    queryset = KategoriObat.objects.all()
    serializer_class = KategoriObatSerializer
    cache_key_prefix = "kategori_obat_list"
    search_fields = ["nama_kategori"]
    ordering_fields = ["nama_kategori", "created_at"]
