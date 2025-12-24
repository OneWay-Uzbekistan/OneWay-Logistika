from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import DriverViewSet, TruckViewSet, LoadViewSet, TaskViewSet, ClientViewSet, get_or_create_driver

router = DefaultRouter()
router.register(r'driver', DriverViewSet)
router.register(r'truck', TruckViewSet)
router.register(r'load', LoadViewSet)
router.register(r'task', TaskViewSet)
router.register(r'client', ClientViewSet)

urlpatterns = [
    path("api-token-auth/", obtain_auth_token, name='api-token-auth'),
    path("get-or-create-driver/", get_or_create_driver, name='get-or-create-driver'),
    path("", include(router.urls)),
]
