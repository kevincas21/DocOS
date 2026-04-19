from rest_framework.routers import DefaultRouter

from .views import EarningsViewSet

router = DefaultRouter()
router.register(r"", EarningsViewSet, basename="earning")

urlpatterns = router.urls
