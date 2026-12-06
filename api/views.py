from django.shortcuts import render
from django.db.models import Exists, OuterRef, Q
from rest_framework import permissions, viewsets

from blog.models import Comment, Post
from products.models import Author, Product, Review
from products.views import with_ratings

from .serializers import CommentSerializer, PostSerializer, ProductSerializer, ReviewSerializer

# Create your views here.

class ReadOnlyAPIViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.AllowAny]


class ProductViewSet(ReadOnlyAPIViewSet):
    serializer_class = ProductSerializer
    lookup_field='slug'
    search_max_length=100

    def get_queryset(self):
        queryset = with_ratings(Product.objects.available())
        product_type = self.request.query_params.get('type')
        if product_type in Product.ProductType.values:
            queryset = queryset.filter(product_type=product_type)
        query = self.request.query_params.get('search', '').strip()[:self.search_max_length]
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Exists(Author.objects.filter(books__product=OuterRef('pk'), name__icontains=query))
            )
        return (
            queryset.select_related('book', 'bundle')
            .prefetch_related('categories', 'book__authors')
            .order_by('-created_at', '-pk')
        )


class PostViewSet(ReadOnlyAPIViewSet):
    serializer_class = PostSerializer
    lookup_field='slug'

    def get_queryset(self):
        return Post.objects.published().select_related('author', 'category').prefetch_related('tags')


class ReviewViewSet(ReadOnlyAPIViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Review.objects.select_related('user', 'product').order_by('-created_at', '-pk')


class CommentViewSet(ReadOnlyAPIViewSet):
    serializer_class = CommentSerializer

    def get_queryset(self):
        return Comment.objects.filter(post__is_published=True).select_related('user', 'post')
