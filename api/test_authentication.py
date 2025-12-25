from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from main.models import DriverProfile, DriverToken, AdminUser

class DriverAuthenticationTests(APITestCase):

    def setUp(self):
        self.register_url = reverse('get-or-create-driver')

    def test_create_driver_profile_and_token(self):
        """
        Ensure we can create a new driver profile and receive a token.
        """
        data = {
            'phone_number': '1234567890',
            'full_name': 'Test Driver',
            'cargo_type_preference': 'Heavy',
            'conditions': 'Deliver only in city A'
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('driver_profile_id', response.data)
        self.assertEqual(DriverProfile.objects.count(), 1)
        self.assertEqual(DriverToken.objects.count(), 1)

        driver_profile = DriverProfile.objects.get(phone_number='1234567890')
        self.assertEqual(driver_profile.full_name, 'Test Driver')
        self.assertEqual(driver_profile.cargo_type_preference, 'Heavy')
        self.assertEqual(driver_profile.conditions, 'Deliver only in city A')

    def test_get_existing_driver_profile_and_token(self):
        """
        Ensure we can retrieve an existing driver profile and its token.
        """
        DriverProfile.objects.create(phone_number='1234567890', full_name='Existing Driver')
        
        data = {
            'phone_number': '1234567890',
            'full_name': 'Existing Driver' # full_name is required even for existing
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('driver_profile_id', response.data)
        self.assertEqual(DriverProfile.objects.count(), 1) # No new driver should be created
        self.assertEqual(DriverToken.objects.count(), 1) # Token should be created if not exists

    def test_missing_required_fields(self):
        """
        Ensure missing phone_number or full_name returns a bad request.
        """
        data = {'full_name': 'Test Driver'} # Missing phone_number
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Phone number and full name are required.', response.data['error'])

        data = {'phone_number': '1234567890'} # Missing full_name
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Phone number and full name are required.', response.data['error'])


class DriverProfileViewSetTests(APITestCase):

    def setUp(self):
        self.driver_profile = DriverProfile.objects.create(
            phone_number='111222333', full_name='Auth Driver'
        )
        self.driver_token = DriverToken.objects.create(driver_profile=self.driver_profile)
        self.driver_profile_list_url = reverse('driverprofile-list')
        
        self.admin_user = AdminUser.objects.create_user(
            username='admin', email='admin@example.com', full_name='Admin User', password='adminpassword', is_staff=True, is_superuser=True
        )
        
        from rest_framework.authtoken.models import Token as AdminToken
        AdminToken.objects.filter(user=self.admin_user).delete() # Ensure no old token interferes
        self.admin_token = AdminToken.objects.create(user=self.admin_user)


    def test_authenticated_driver_can_list_own_profile(self):
        """
        Ensure an authenticated driver can list their own profile.
        """
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.driver_token.key}')
        response = self.client.get(self.driver_profile_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.driver_profile.id)

    def test_unauthenticated_cannot_list_profiles(self):
        """
        Ensure unauthenticated requests to DriverProfile list are rejected.
        """
        response = self.client.get(self.driver_profile_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_driver_token_cannot_list_profiles(self):
        """
        Ensure requests with invalid driver token are rejected.
        """
        self.client.credentials(HTTP_AUTHORIZATION='Token invalidtoken')
        response = self.client.get(self.driver_profile_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('Invalid token.', str(response.data))

    def test_blocked_driver_cannot_list_profiles(self):
        """
        Ensure a blocked driver cannot authenticate.
        """
        self.driver_profile.is_blocked = True
        self.driver_profile.save()
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.driver_token.key}')
        response = self.client.get(self.driver_profile_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('Driver account is blocked.', str(response.data))

    def test_admin_user_can_list_all_driver_profiles(self):
        """
        Ensure an admin user can list all driver profiles.
        """
        DriverProfile.objects.create(phone_number='444555666', full_name='Another Driver')
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.admin_token.key}')
        response = self.client.get(self.driver_profile_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) # Should see both drivers

