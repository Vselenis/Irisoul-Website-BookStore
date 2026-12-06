from rest_framework import serializers
from blog.models import Comment, Post
from products.models import Product,Review


class AbsoluteUrlMixin:
    def get_url(self, obj):
        path = obj.get_absolute_url()
        request= self.context.get('request')
        return request.build_absolute_uri(path) if request else path


class ProductLinkSerializer(AbsoluteUrlMixin, serializers.ModelSerializer):
    type=serializers.CharField(source='product_type', read_only=True)
    url=serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields=[
            'id',
            'type',
            'title',
            'url'
        ]


class ProductSerializer(AbsoluteUrlMixin, serializers.ModelSerializer):
    type = serializers.CharField(source='product_type', read_only=True)
    type_display = serializers.CharField(source='get_product_type_display', read_only=True)
    url = serializers.SerializerMethodField()
    current_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    has_promo =serializers.BooleanField(read_only=True)
    is_bundle= serializers.BooleanField(read_only=True)
    is_free_pdf = serializers.BooleanField(read_only=True)
    authors = serializers.SerializerMethodField()
    categories =serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')
    avg_rating = serializers.SerializerMethodField()
    review_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields=[
            'id',
            'type',
            'type_display',
            'title',
            'slug',
            'url',
            'image',
            'price',
            'current_price',
            'has_promo',
            'is_bundle',
            'is_free_pdf',
            'authors',
            'categories',
            'avg_rating',
            'review_count',
        ]

    def get_authors(self, obj):
        book = obj.book_details
        return [author.name for author in book.authors.all()] if book else []

    def get_avg_rating(self, obj):
        return round(float(obj.avg_rating), 1)


class PostLinkSerializer(AbsoluteUrlMixin, serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields=[
            'id',
            'title',
            'url'
        ]


class PostSerializer(AbsoluteUrlMixin, serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    category = serializers.CharField(source='category.name', read_only=True)
    tags = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')
    author = serializers.CharField(source='author_name', read_only=True)

    class Meta:
        model = Post
        fields=[
            'id',
            'title',
            'slug',
            'url',
            'image',
            'category',
            'tags',
            'author',
            'published_at',
            'content'
        ]


class ReviewSerializer(serializers.ModelSerializer):
    product =ProductLinkSerializer(read_only=True)
    user = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Review
        fields=[
            'id',
            'product',
            'user',
            'rating',
            'comment',
            'created_at'
        ]


class CommentSerializer(serializers.ModelSerializer):
    post =PostLinkSerializer(read_only=True)
    user = serializers.CharField(source='user.username', read_only=True)
    parent = serializers.IntegerField(source='parent_id', read_only=True)

    class Meta:
        model = Comment
        fields=[
            'id',
            'post',
            'user',
            'parent',
            'content',
            'created_at'
        ]
