from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from products.models import Product

from .models import WishlistItem

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'
AJAX = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}


class WishlistTests(TestCase):
    def test_add_requires_login_and_never_duplicates(self):
        product = Product.objects.create(
            title='The Hobbit',
            slug='the-hobbit',
            description='Test description',
            price=Decimal('15.00'),
            image='products/test.jpg',
        )
        url = reverse('wishlist:add', args=[product.pk])

        response = self.client.post(url, **AJAX)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {'login_url': reverse('accounts:login')})
        self.assertFalse(WishlistItem.objects.exists())

        user = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        self.client.force_login(user)
        self.client.post(url, **AJAX)
        response = self.client.post(url, **AJAX)
        self.assertEqual(response.json(), {'in_wishlist': True, 'count': 1})
        self.assertEqual(WishlistItem.objects.filter(user=user, product=product).count(), 1)
