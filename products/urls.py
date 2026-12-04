from django.urls import path

from .models import Product
from .views import ProductListView, ProductDetailView, FreePDFDownloadView, ProductSearchView, ReviewDeleteView, ReviewUpdateView

app_name = 'products'

urlpatterns = [
    path('search/', ProductSearchView.as_view(), name= 'search'),
    path('reviews/<int:pk>/edit/', ReviewUpdateView.as_view(), name='review-edit'),
    path('reviews/<int:pk>/delete/', ReviewDeleteView.as_view(), name='review-delete'),
    path(
        'books/',
        ProductListView.as_view(
            product_type=Product.ProductType.BOOK,
            heading='Books',
            offers = (
                'bundles',
                'deals',
                'free_pdf'
            ),
        ),
        name='book-list',
    ),
    path(
        'books/<slug:slug>/',
        ProductDetailView.as_view(product_type=Product.ProductType.BOOK),
        name='book-detail',
    ),
    path(
        'books/<slug:slug>/download/',
        FreePDFDownloadView.as_view(product_type=Product.ProductType.BOOK),
        name='book-download',
    ),


    path(
        'board-games/',
        ProductListView.as_view(
            product_type=Product.ProductType.BOARD_GAME,
            heading='Board Games',
            offers=(
                'bundles', 'deals'),
        ),
        name='board_game-list',
    ),
    path(
        'board-games/<slug:slug>/',
        ProductDetailView.as_view(
            product_type=Product.ProductType.BOARD_GAME,
            related_title='Related Board Games',
        ),
        name='board_game-detail',
    ),
]
