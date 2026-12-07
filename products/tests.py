from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .models import Bundle, Product, Review

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'


def make_product(title, slug, price='15.00', product_type=Product.ProductType.BOOK, **extra):
    return Product.objects.create(
        title=title,
        slug=slug,
        description='Test description',
        price=Decimal(price),
        product_type=product_type,
        image='products/test.jpg',
        **extra,
    )


class ProductPriceTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()

    def product_on_sale(self, start, end):
        return Product(
            title='The Hobbit',
            slug='the-hobbit',
            price=Decimal('15.00'),
            promo_price=Decimal('12.50'),
            promo_start=start,
            promo_end=end,
        )

    def test_sale_price_applies_during_sale_dates(self):
        product = self.product_on_sale(self.today, self.today + timedelta(days=7))
        self.assertTrue(product.has_promo)
        self.assertEqual(product.current_price, Decimal('12.50'))
        self.assertEqual(product.saving, Decimal('2.50'))

    def test_regular_price_before_and_after_sale_dates(self):
        not_started = self.product_on_sale(self.today + timedelta(days=1), None)
        ended = self.product_on_sale(self.today - timedelta(days=10), self.today - timedelta(days=1))
        for product in (not_started, ended):
            self.assertFalse(product.has_promo)
            self.assertEqual(product.current_price, Decimal('15.00'))

    def test_address_depends_on_product_type(self):
        book = Product(slug='the-hobbit', product_type=Product.ProductType.BOOK)
        board_game = Product(slug='catan', product_type=Product.ProductType.BOARD_GAME)
        self.assertEqual(book.get_absolute_url(), '/books/the-hobbit/')
        self.assertEqual(board_game.get_absolute_url(), '/board-games/catan/')


class BundleTests(TestCase):
    def test_bundle_price_is_discounted_and_rounded_down(self):
        bundle = Bundle.objects.create(product=make_product('Fantasy Box', 'fantasy-box', price='0.00'), discount_percent=15)
        bundle.items.set([
            make_product('Book One', 'book-one', price='9.99'),
            make_product('Book Two', 'book-two', price='5.00'),
        ])
        self.assertEqual(bundle.calculate_prices(), (Decimal('14.99'), Decimal('12.74')))

    def test_inactive_or_expired_bundles_are_not_available(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        active = make_product('Active Box', 'active-box')
        inactive = make_product('Inactive Box', 'inactive-box')
        expired = make_product('Expired Box', 'expired-box')
        Bundle.objects.create(product=active, discount_percent=10)
        Bundle.objects.create(product=inactive, discount_percent=10, is_active=False)
        Bundle.objects.create(product=expired, discount_percent=10, available_until=yesterday)
        available = set(Product.objects.available())
        self.assertIn(active, available)
        self.assertNotIn(inactive, available)
        self.assertNotIn(expired, available)
        self.assertFalse(Product.objects.get(pk=expired.pk).is_available)


class FreePDFDownloadTests(TestCase):
    def test_download_requires_login(self):
        product = make_product('Free Tales', 'free-tales', price='0.00', free_pdf='free_pdfs/free-tales.pdf')
        response = self.client.get(reverse('products:book-download', kwargs={'slug': product.slug}))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={product.get_absolute_url()}",
            fetch_redirect_response=False,
        )


class ReviewTests(TestCase):
    def setUp(self):
        self.product = make_product('The Hobbit', 'the-hobbit')
        self.product_url = self.product.get_absolute_url()
        self.maria = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        self.ivan = User.objects.create_user('ivan', 'ivan@example.com', PASSWORD)

    def create_review(self):
        return Review.objects.create(product=self.product, user=self.maria, rating=5, comment='A wonderful adventure.')

    def test_logged_in_user_can_post_review(self):
        self.client.force_login(self.maria)
        response = self.client.post(self.product_url, {'rating': '5', 'comment': 'A wonderful adventure.'})
        self.assertRedirects(response, f'{self.product_url}#reviews', fetch_redirect_response=False)
        review = Review.objects.get(product=self.product, user=self.maria)
        self.assertEqual(review.rating, 5)

    def test_only_one_review_per_user_and_product(self):
        self.create_review()
        self.client.force_login(self.maria)
        response = self.client.post(self.product_url, {'rating': '1', 'comment': 'Second review'})
        self.assertEqual(response.status_code, 200)
        reviews = Review.objects.filter(product=self.product, user=self.maria)
        self.assertEqual(reviews.count(), 1)
        self.assertEqual(reviews.get().comment, 'A wonderful adventure.')

    def test_owner_can_edit_own_review(self):
        review = self.create_review()
        self.client.force_login(self.maria)
        response = self.client.post(
            reverse('products:review-edit', args=[review.pk]),
            {'rating': '4', 'comment': 'Still very good.'},
        )
        self.assertRedirects(response, f'{self.product_url}#reviews', fetch_redirect_response=False)
        review.refresh_from_db()
        self.assertEqual((review.rating, review.comment), (4, 'Still very good.'))

    def test_other_user_cannot_edit_or_delete_review(self):
        review = self.create_review()
        self.client.force_login(self.ivan)
        edit = self.client.post(reverse('products:review-edit', args=[review.pk]), {'rating': '1', 'comment': 'Changed'})
        delete = self.client.post(reverse('products:review-delete', args=[review.pk]))
        self.assertEqual(edit.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        review.refresh_from_db()
        self.assertEqual((review.rating, review.comment), (5, 'A wonderful adventure.'))
