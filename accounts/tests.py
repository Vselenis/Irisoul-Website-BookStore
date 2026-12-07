from django.contrib.auth import SESSION_KEY
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import User

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'


class RegistrationTests(TestCase):
    def test_registration_creates_account_and_logs_in(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newreader',
            'email': 'newreader@example.com',
            'password1': PASSWORD,
            'password2': PASSWORD,
        })
        self.assertRedirects(response, reverse('core:home'), fetch_redirect_response=False)
        user = User.objects.get(email='newreader@example.com')
        self.assertEqual(user.username, 'newreader')
        self.assertEqual(int(self.client.session[SESSION_KEY]), user.pk)


class LoginTests(TestCase):
    def test_login_with_email_ignores_letter_case(self):
        user = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        response = self.client.post(reverse('accounts:login'), {
            'username': 'Maria@Example.COM',
            'password': PASSWORD,
        })
        self.assertRedirects(response, reverse('core:home'), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session[SESSION_KEY]), user.pk)


class StaffGroupTests(TestCase):
    def get_permissions(self, group_name):
        permissions = Group.objects.get(name=group_name).permissions.all()
        codenames = set(permissions.values_list('codename', flat=True))
        app_labels = set(permissions.values_list('content_type__app_label', flat=True))
        return codenames, app_labels

    def test_staff_groups_have_distinct_permissions(self):
        store_managers, store_apps = self.get_permissions('Store Managers')
        blog_editors, blog_apps = self.get_permissions('Blog Editors')
        self.assertEqual(len(store_managers), 32)
        self.assertEqual(len(blog_editors), 14)
        self.assertEqual(store_apps, {'products'})
        self.assertEqual(blog_apps, {'blog'})
        self.assertIn('add_bookproduct', store_managers)
        self.assertIn('delete_review', store_managers)
        self.assertNotIn('delete_bookproduct', store_managers)
        self.assertIn('delete_post', blog_editors)
