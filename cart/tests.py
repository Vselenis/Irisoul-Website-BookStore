from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from products.models import Product
from wishlist.models import MAX_QUANTITY

from .models import CartItem
from .summary import CartSummary

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'


def make_product(title, slug, price='15.00', **extra):
    return Product.objects.create(
        title=title,
        slug=slug,
        description='Test description',
        price=Decimal(price),
        image='products/test.jpg',
        **extra,
    )


class CartTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        self.product = make_product('The Hobbit', 'the-hobbit')
        self.add_url = reverse('cart:add', args=[self.product.pk])

    def test_visitor_must_log_in_to_add_to_cart(self):
        response = self.client.post(self.add_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('cart:cart')}",
            fetch_redirect_response=False,
        )
        self.assertFalse(CartItem.objects.exists())

    def test_adding_same_product_twice_increases_quantity(self):
        self.client.force_login(self.user)
        self.client.post(self.add_url)
        self.client.post(self.add_url)
        item = CartItem.objects.get(user=self.user, product=self.product)
        self.assertEqual(item.quantity, 2)

    def test_quantity_never_exceeds_maximum(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=MAX_QUANTITY - 1)
        self.client.force_login(self.user)
        self.client.post(self.add_url, {'quantity': 5})
        item = CartItem.objects.get(user=self.user, product=self.product)
        self.assertEqual(item.quantity, MAX_QUANTITY)

    def test_free_pdf_cannot_be_added_to_cart(self):
        free_pdf = make_product('Free Tales', 'free-tales', price='0.00', free_pdf='free_pdfs/free-tales.pdf')
        self.client.force_login(self.user)
        response = self.client.post(reverse('cart:add', args=[free_pdf.pk]))
        self.assertRedirects(response, reverse('cart:cart'), fetch_redirect_response=False)
        self.assertFalse(CartItem.objects.filter(product=free_pdf).exists())

    def test_free_shipping_starts_at_100_euro(self):
        CartItem.objects.create(user=self.user, product=make_product('Atlas', 'atlas', price='99.99'), quantity=1)
        summary = CartSummary.for_user(self.user)
        self.assertFalse(summary.free_shipping)
        self.assertEqual(
            (summary.subtotal, summary.shipping, summary.total),
            (Decimal('99.99'), Decimal('10.00'), Decimal('109.99')),
        )
        CartItem.objects.create(user=self.user, product=make_product('Bookmark', 'bookmark', price='0.01'), quantity=1)
        summary = CartSummary.for_user(self.user)
        self.assertTrue(summary.free_shipping)
        self.assertEqual(
            (summary.subtotal, summary.shipping, summary.total),
            (Decimal('100.00'), Decimal('0.00'), Decimal('100.00')),
        )
