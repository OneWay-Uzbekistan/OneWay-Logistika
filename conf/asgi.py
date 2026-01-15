# backand/OneWay/conf/asgi.py

import os
import sys
from pathlib import Path
import time # Import time for sleep
from django.core.asgi import get_asgi_application

# Add your project root to the Python path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'conf.settings')

# This is a critical point: ensure Django is fully set up before importing anything that
# might depend on settings.
import django
django.setup()
time.sleep(0.1) # Give settings a moment to fully initialize (sometimes needed in Channels)

# Now that Django settings are configured, import Channels-related modules
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.db import DatabaseSyncToAsync
from django.contrib.auth.models import AnonymousUser
from django.db import close_old_connections
from channels.sessions import SessionMiddlewareStack # Moved import here
import conf.routing # Moved import here

@DatabaseSyncToAsync
def get_user(scope):
    """
    Return the user model instance for a given scope,
    closing old database connections first.
    """
    close_old_connections()
    if "session" not in scope:
        return None
    session = scope["session"]
    user = session.get("_auth_user_id")
    if user is None:
        return None
    
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    try:
        return User.objects.get(pk=user)
    except User.DoesNotExist:
        return None

class ConditionalAuthMiddleware:
    """
    Middleware that only performs authentication for specific paths.
    """
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['path'].startswith('/ws/shippers/'):
            scope['user'] = await get_user(scope)
        else:
            scope['user'] = AnonymousUser()
        
        return await self.app(scope, receive, send)

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": URLRouter(conf.routing.websocket_urlpatterns),
})

application = SessionMiddlewareStack(
    ConditionalAuthMiddleware(application)
)
