"""
Cache-aside helpers shared by all read-heavy endpoints (Obat, Supplier,
Kategori, Stok, Riwayat Transaksi).

Flow implemented here (matches the architecture description):
    1. On GET list/detail -> check Redis first.
    2. If HIT -> return cached payload immediately (no DB hit at all).
    3. If MISS -> read from the PostgreSQL REPLICA (via the DB router),
       serialize, store into Redis with a TTL, then return it.
    4. On POST/PUT/PATCH/DELETE -> write goes to PRIMARY, then the
       relevant cache keys are invalidated so the next read is fresh.
"""

from django.conf import settings
from django.core.cache import cache
from rest_framework.response import Response


class CachedListMixin:
    """
    Mixin for DRF ViewSets that caches the `list` action response in
    Redis, and automatically invalidates the cache whenever the
    underlying data is written to (create/update/delete).

    Usage:
        class ObatViewSet(CachedListMixin, viewsets.ModelViewSet):
            cache_key_prefix = "obat_list"
            ...
    """

    cache_key_prefix = "generic_list"
    cache_ttl = None  # falls back to settings.CACHE_TTL

    def _build_cache_key(self, request):
        query_string = request.GET.urlencode()
        return f"{self.cache_key_prefix}:{query_string}"

    def list(self, request, *args, **kwargs):
        cache_key = self._build_cache_key(request)
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            response = Response(cached_data)
            response["X-Cache"] = "HIT"
            return response

        response = super().list(request, *args, **kwargs)
        ttl = self.cache_ttl or getattr(settings, "CACHE_TTL", 300)
        cache.set(cache_key, response.data, timeout=ttl)
        response["X-Cache"] = "MISS"
        return response

    def _invalidate_cache(self):
        # Redis LOCATION uses django_redis; we can pattern-delete all
        # cached variants (different query params) for this resource.
        try:
            cache.delete_pattern(f"{self.cache_key_prefix}:*")
        except AttributeError:
            # Fallback for cache backends without delete_pattern support
            cache.clear()

    def perform_create(self, serializer):
        super().perform_create(serializer)
        self._invalidate_cache()

    def perform_update(self, serializer):
        super().perform_update(serializer)
        self._invalidate_cache()

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        self._invalidate_cache()
