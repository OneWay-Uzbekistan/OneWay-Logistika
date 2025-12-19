from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from main.models import Driver
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model

class AuthTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.username = "+998991234567"
        self.password = "testpassword"
        user = Driver(number=self.username, name="Test User")
        user.set_password(self.password)
        user.save()
        self.user = user
        Token.objects.create(user=self.user)

    def test_obtain_auth_token(self):
        """
        Ensure we can obtain an auth token.
        """
        response = self.client.post(
            reverse('api-token-auth'),
            {'username': self.username, 'password': self.password},
            format='json'
        )
    def test_authenticated_access_to_driver_list(self):
        """
        Ensure authenticated users can access the driver list.
        """
        token = Token.objects.get(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        response = self.client.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_access_to_driver_list(self):
        """
        Ensure unauthenticated users cannot access the driver list.
        """
        response = self.client.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


    def test_authenticated_access_to_driver_list(self):
        """
        Ensure authenticated users can access the driver list.
        """
        token = Token.objects.get(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        response = self.client.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_access_to_driver_list(self):
        """
        Ensure unauthenticated users cannot access the driver list.
        """
        response = self.client.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
