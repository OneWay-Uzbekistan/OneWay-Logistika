from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from main.models import DriverProfile, DriverToken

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
