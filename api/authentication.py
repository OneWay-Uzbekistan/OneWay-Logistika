from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework import permissions
from main.models import DriverProfile, DriverToken, AdminUser

class DriverTokenAuthentication(TokenAuthentication):
    model = DriverToken

    def authenticate_credentials(self, key):
        try:
            token = self.model.objects.select_related('driver_profile').get(key=key)
        except self.model.DoesNotExist:
            return None # Return None to allow other authentication classes to try

        if token.driver_profile.is_blocked: # Using is_blocked field
            raise AuthenticationFailed('Driver account is blocked.')

        return (token.driver_profile, token)

class IsSuperUserOrDispatcher(permissions.BasePermission):
    """
    Custom permission to only allow access to Superusers or Dispatchers.
    """
    def has_permission(self, request, view):
        # Check if the user is authenticated and is an instance of AdminUser
        if not request.user or not request.user.is_authenticated or not isinstance(request.user, AdminUser):
            return False
        # Check if the user's role is one of the allowed roles
        return request.user.role in ['SUPERUSER', 'DISPATCHER']

class IsSuperUserOrReadOnlyDispatcher(permissions.BasePermission):
    """
    Custom permission to allow full access to Superusers,
    but read-only access to Dispatchers.
    """
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not isinstance(user, AdminUser):
            return False

        if user.role == 'SUPERUSER':
            return True
        
        if user.role == 'DISPATCHER':
            return request.method in permissions.SAFE_METHODS
            
        return False

