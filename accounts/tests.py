from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from tracker.models import UserProfile

class SettingsViewTests(TestCase):
    def setUp(self):
        self.user_password = 'testpassword123'
        self.user = User.objects.create_user(username='testuser', password=self.user_password)

    def test_access_settings_creates_userprofile_if_missing(self):
        # Make sure UserProfile does not exist initially
        self.assertFalse(UserProfile.objects.filter(user=self.user).exists())

        self.client.login(username='testuser', password=self.user_password)
        response = self.client.get(reverse('settings'))
        self.assertEqual(response.status_code, 200)

        # Check UserProfile is created
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())

    def test_profile_update(self):
        # Ensure UserProfile exists for update
        profile = UserProfile.objects.create(user=self.user)

        self.client.login(username='testuser', password=self.user_password)
        data = {
            'update_profile': True,
            'username': 'testuser',
            'email': 'testuser@example.com',
            'bio': 'Updated bio text',
        }
        # Since the forms handle UserUpdateForm and ProfileUpdateForm,
        # and profile_picture is an ImageField defaulted, we'll test text fields.

        response = self.client.post(reverse('settings'), data)
        self.assertRedirects(response, reverse('settings'))

        # Refresh user and profile
        self.user.refresh_from_db()
        profile.refresh_from_db()
        self.assertEqual(self.user.email, 'testuser@example.com')
        self.assertEqual(profile.bio, 'Updated bio text')

    def test_password_change_success(self):
        self.client.login(username='testuser', password=self.user_password)
        data = {
            'change_password': True,
            'old_password': self.user_password,
            'new_password1': 'newstrongpassword123',
            'new_password2': 'newstrongpassword123',
        }
        response = self.client.post(reverse('settings'), data)
        self.assertRedirects(response, reverse('login'))

        # Check if user can login with new password
        self.user.refresh_from_db()
        login_successful = self.client.login(username='testuser', password='newstrongpassword123')
        self.assertTrue(login_successful)

    def test_password_change_wrong_old_password(self):
        self.client.login(username='testuser', password=self.user_password)
        data = {
            'change_password': True,
            'old_password': 'wrongpassword',
            'new_password1': 'newstrongpassword123',
            'new_password2': 'newstrongpassword123',
        }
        response = self.client.post(reverse('settings'), data)
        self.assertEqual(response.status_code, 200)

        # The password should remain unchanged
        login_successful = self.client.login(username='testuser', password=self.user_password)
        self.assertTrue(login_successful)

    def test_password_change_mismatched_new_passwords(self):
        self.client.login(username='testuser', password=self.user_password)
        data = {
            'change_password': True,
            'old_password': self.user_password,
            'new_password1': 'newstrongpassword123',
            'new_password2': 'differentpassword',
        }
        response = self.client.post(reverse('settings'), data)
        self.assertEqual(response.status_code, 200)

        # The password should remain unchanged
        login_successful = self.client.login(username='testuser', password=self.user_password)
        self.assertTrue(login_successful)
