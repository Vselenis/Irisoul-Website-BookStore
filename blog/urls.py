from django.urls import path

from .views import PostDetailView, PostListView,CommentDeleteView, CommentUpdateView

app_name = 'blog'

urlpatterns = [
    path('blog/', PostListView.as_view(), name='post-list'),
    path('blog/<slug:slug>/', PostDetailView.as_view(), name='post-detail'),
    path('blog/comments/<int:pk>/edit/', CommentUpdateView.as_view(), name='comment-edit'),
    path('blog/comments/<int:pk>/delete/', CommentDeleteView.as_view(), name='comment-delete'),
]
