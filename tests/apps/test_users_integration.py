"""
Integration tests for Users app.
Tests the complete flow through all layers: views → services → repositories → database.
"""

from django.contrib.auth import get_user_model
from django.test import APITestCase
from rest_framework.test import APIClient

from apps.users.services import UserService
from core.exceptions import ConflictException, ValidationException

User = get_user_model()


class UserRegistrationIntegrationTest(APITestCase):
    """Test user registration through all layers."""

    def setUp(self):
        self.client = APIClient()
        self.service = UserService()
        self.register_url = "/api/users/"

    def test_successful_user_registration_api(self):
        """Test successful user registration via API."""
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["email"], "newuser@example.com")

        # Verify user was created
        user = User.objects.get(email="newuser@example.com")
        self.assertIsNotNone(user)
        self.assertTrue(user.check_password("securepass123"))

    def test_duplicate_email_registration(self):
        """Test registration with existing email."""
        # Create first user
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="pass123",
        )

        # Try to register with same email
        data = {
            "username": "newuser",
            "email": "existing@example.com",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, 409)

    def test_registration_via_service(self):
        """Test user registration through service layer."""
        user_data = {
            "username": "serviceuser",
            "email": "service@example.com",
            "password": "securepass123",
        }

        user = self.service.register_user(user_data)

        self.assertIsNotNone(user.id)
        self.assertEqual(user.email, "service@example.com")

    def test_registration_validation(self):
        """Test validation in service layer."""
        # Invalid email
        with self.assertRaises(ValidationException):
            self.service.register_user(
                {
                    "username": "user",
                    "email": "invalid-email",
                    "password": "pass123",
                }
            )

        # Short username
        with self.assertRaises(ValidationException):
            self.service.register_user(
                {
                    "username": "ab",
                    "email": "valid@example.com",
                    "password": "pass123",
                }
            )

        # Short password
        with self.assertRaises(ValidationException):
            self.service.register_user(
                {
                    "username": "validuser",
                    "email": "valid@example.com",
                    "password": "short",
                }
            )


class UserRetrievalIntegrationTest(APITestCase):
    """Test user retrieval through all layers."""

    def setUp(self):
        self.client = APIClient()
        self.service = UserService()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="pass123",
            first_name="Test",
            last_name="User",
        )
        self.client.force_authenticate(user=self.user)

    def test_get_user_by_id_api(self):
        """Test retrieving user via API."""
        url = f"/api/users/{self.user.id}/"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "test@example.com")

    def test_get_user_by_id_service(self):
        """Test retrieving user via service."""
        user = self.service.get_user_by_id(user_id=self.user.id)

        self.assertEqual(user.id, self.user.id)
        self.assertEqual(user.email, "test@example.com")

    def test_get_nonexistent_user(self):
        """Test retrieving non-existent user."""
        with self.assertRaises(Exception):  # NotFoundException
            self.service.get_user_by_id(user_id=9999)

    def test_get_current_user_profile(self):
        """Test getting current user's profile."""
        response = self.client.get("/api/users/me/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "test@example.com")
        self.assertEqual(response.data["username"], "testuser")


class UserUpdateIntegrationTest(APITestCase):
    """Test user updates through all layers."""

    def setUp(self):
        self.client = APIClient()
        self.service = UserService()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="pass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_update_user_api(self):
        """Test updating user via API."""
        data = {
            "first_name": "Updated",
            "last_name": "Name",
        }
        url = f"/api/users/{self.user.id}/"
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["first_name"], "Updated")

    def test_update_user_service(self):
        """Test updating user via service."""
        update_data = {"first_name": "Service", "phone": "1234567890"}
        user = self.service.update_user(self.user.id, update_data)

        self.assertEqual(user.first_name, "Service")
        self.assertEqual(user.phone, "1234567890")

    def test_update_with_duplicate_email(self):
        """Test updating to existing email."""
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="pass123",
        )

        with self.assertRaises(ConflictException):
            self.service.update_user(self.user.id, {"email": other_user.email})


class UserDeletionIntegrationTest(APITestCase):
    """Test user deletion through all layers."""

    def setUp(self):
        self.client = APIClient()
        self.service = UserService()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="pass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_delete_user_api(self):
        """Test deleting user via API."""
        url = f"/api/users/{self.user.id}/"
        response = self.client.delete(url)

        self.assertEqual(response.status_code, 204)
        self.assertFalse(User.objects.filter(id=self.user.id).exists())

    def test_delete_user_service(self):
        """Test deleting user via service."""
        user_id = self.user.id
        result = self.service.delete_user(user_id)

        self.assertTrue(result)
        self.assertFalse(User.objects.filter(id=user_id).exists())
