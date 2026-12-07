from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from products.models import Product, Review

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'


def make_product(title, slug, product_type):
    return Product.objects.create(
        title=title,
        slug=slug,
        description='Test description',
        price=Decimal('15.00'),
        product_type=product_type,
        image='products/test.jpg',
    )


class APITests(TestCase):
    def setUp(self):
        self.book = make_product('The Hobbit', 'the-hobbit', Product.ProductType.BOOK)
        self.board_game = make_product('Catan', 'catan', Product.ProductType.BOARD_GAME)

    def test_products_filter_by_type_with_correct_address(self):
        response = self.client.get(reverse('api:product-list'), {'type': 'board_game'})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['count'], 1)
        result = data['results'][0]
        self.assertEqual((result['title'], result['type']), ('Catan', 'board_game'))
        self.assertEqual(result['url'], 'http://testserver/board-games/catan/')

    def test_api_is_read_only_and_hides_emails(self):
        user = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        Review.objects.create(product=self.book, user=user, rating=5, comment='Loved it')
        url = reverse('api:review-list')
        self.assertEqual(self.client.post(url, {'rating': 1}).status_code, 405)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['results'][0]['user'], 'maria')
        self.assertNotContains(response, 'maria@example.com')
