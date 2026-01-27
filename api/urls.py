from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import (
    DriverProfileViewSet, TruckViewSet, ManualTruckViewSet, LoadViewSet, TaskViewSet, ClientViewSet, 
    get_or_create_driver, get_all_locations, get_available_trucks, edit_driver_profile,
    LoadSettingsViewSet, get_map_data, delete_own_account
)

router = DefaultRouter()
router.register(r'driver-profiles', DriverProfileViewSet, basename='driverprofile')
router.register(r'trucks', TruckViewSet)
router.register(r'manual-trucks', ManualTruckViewSet, basename='manualtruck')
router.register(r'loads', LoadViewSet)
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'clients', ClientViewSet)
router.register(r'load-settings', LoadSettingsViewSet, basename='loadsettings')

urlpatterns = [
    path("", include(router.urls)),
    path("get-or-create-driver/", get_or_create_driver, name='get-or-create-driver'),
    path("all-locations/", get_all_locations, name='all-locations'),
    path("available-trucks/", get_available_trucks, name='available-trucks'),
    path("edit-driver-profile/", edit_driver_profile, name='edit-driver-profile'),
    path("map-data/", get_map_data, name='get-map-data'),
    path("driver/delete-account/", delete_own_account, name='delete-own-account'),
]
