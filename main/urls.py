from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('trucks/', views.trucks_list, name='trucks_list'),
    path('truck/add/', views.add_truck, name='add_truck'),
    path('truck/<int:truck_id>/edit/', views.edit_truck, name='edit_truck'),
    path('driver/<int:driver_id>/block/', views.block_driver, name='block_driver'),
    path('driver/<int:driver_id>/unblock/', views.unblock_driver, name='unblock_driver'),
    path('map/', views.map_view, name='map_view'),
    path('shippers/', views.shippers_list, name='shippers_list'),
    path('reports/', views.reports_view, name='reports_view'),
    path('settings/', views.settings_view, name='settings'),
    path('logged-out/', views.logged_out_view, name='logged_out'),
]