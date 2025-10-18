from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Property

class PropertyAPITests(APITestCase):

    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        # Create a test property
        self.property = Property.objects.create(
            title="Test Property",
            description="A beautiful test property",
            monthly_rent=1000,
            landlord=self.user
        )

    def test_get_properties(self):
        # Test retrieving the list of properties
        response = self.client.get('/properties/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_property_detail(self):
        # Test retrieving a single property detail
        response = self.client.get(f'/properties/{self.property.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_property(self):
        # Test creating a new property
        data = {
            "title": "New Property",
            "description": "A newly created property",
            "monthly_rent": 1200
        }
        response = self.client.post('/properties/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_update_property(self):
        # Test updating an existing property
        data = {
            "title": "Updated Property Title"
        }
        response = self.client.patch(f'/properties/{self.property.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_property(self):
        # Test deleting a property
        response = self.client.delete(f'/properties/{self.property.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
