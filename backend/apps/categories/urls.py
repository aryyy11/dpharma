from rest_framework.routers import DefaultRouter

from .views import KategoriObatViewSet

router = DefaultRouter()
router.register("", KategoriObatViewSet, basename="kategori-obat")

urlpatterns = router.urls
