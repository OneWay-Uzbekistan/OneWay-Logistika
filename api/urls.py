from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import DriverProfileViewSet, TruckViewSet, LoadViewSet, TaskViewSet, ClientViewSet, get_or_create_driver # Updated imports

router = DefaultRouter()
router.register(r'driver-profiles', DriverProfileViewSet)
router.register(r'truck', TruckViewSet)
router.register(r'load', LoadViewSet)
router.register(r'task', TaskViewSet)
router.register(r'client', ClientViewSet)

urlpatterns = [
    path("get-or-create-driver/", get_or_create_driver, name='get-or-create-driver'),
    path("", include(router.urls)),
]
