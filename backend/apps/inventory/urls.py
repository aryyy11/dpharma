from rest_framework.routers import DefaultRouter

from .views import ObatKeluarView, ObatMasukView, StokObatViewSet, TransaksiStokViewSet
from django.urls import path

router = DefaultRouter()
router.register("stock", StokObatViewSet, basename="stok-obat")
router.register("transactions", TransaksiStokViewSet, basename="transaksi-stok")

urlpatterns = [
    path("stock-in/", ObatMasukView.as_view(), name="obat-masuk"),
    path("stock-out/", ObatKeluarView.as_view(), name="obat-keluar"),
] + router.urls
