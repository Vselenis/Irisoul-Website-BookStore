from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CommentViewSet, PostViewSet, ProductViewSet, ReviewViewSet

app_name ='api'

router = DefaultRouter()
router.register('products', ProductViewSet, basename='product')
router.register('posts', PostViewSet, basename='post')
router.register('reviews', ReviewViewSet, basename='review')
router.register('comments', CommentViewSet, basename='comment')

urlpatterns = [
    path('', include(router.urls)),
]
