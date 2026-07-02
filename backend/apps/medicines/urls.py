from rest_framework.routers import DefaultRouter

from .views import ObatViewSet

router = DefaultRouter()
router.register("", ObatViewSet, basename="obat")

urlpatterns = router.urls
