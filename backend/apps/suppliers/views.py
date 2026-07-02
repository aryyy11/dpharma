from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.cache_utils import CachedListMixin

from .models import Supplier
from .serializers import SupplierSerializer


@extend_schema_view(
    list=extend_schema(tags=["Supplier"], summary="List supplier (cached via Redis, read from replica)"),
    retrieve=extend_schema(tags=["Supplier"], summary="Detail supplier"),
    create=extend_schema(tags=["Supplier"], summary="Tambah supplier (write ke primary)"),
    update=extend_schema(tags=["Supplier"], summary="Update supplier"),
    partial_update=extend_schema(tags=["Supplier"], summary="Update sebagian supplier"),
    destroy=extend_schema(tags=["Supplier"], summary="Hapus supplier"),
)
class SupplierViewSet(CachedListMixin, viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    cache_key_prefix = "supplier_list"
    filterset_fields = ["is_active"]
    search_fields = ["nama_supplier", "email", "telepon"]
    ordering_fields = ["nama_supplier", "created_at"]
