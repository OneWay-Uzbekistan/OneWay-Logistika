from django.urls import re_path, path
from api import consumers

websocket_urlpatterns = [
    re_path(r'ws/location/(?P<driver_id>\w+)/$', consumers.LocationConsumer.as_asgi()),
    path('ws/shippers/', consumers.ShippersConsumer.as_asgi()),
    re_path(r'ws/driver-notifications/(?P<driver_id>\w+)/$', consumers.DriverNotificationConsumer.as_asgi()),
    path('ws/dashboard/map/', consumers.MapDashboardConsumer.as_asgi()),
]
