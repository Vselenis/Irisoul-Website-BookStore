from django.test import TestCase

from accounts.models import User

from .models import Category, Comment, Post

# Create your tests here.

PASSWORD = 'Bookland-Test-2026!'


class BlogTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user('editor', 'editor@example.com', PASSWORD)
        self.category = Category.objects.create(name='Reviews', slug='reviews')

    def make_post(self, slug, is_published=True):
        return Post.objects.create(
            title=slug.replace('-', ' ').title(),
            slug=slug,
            image='blog/test.jpg',
            content='Post content',
            category=self.category,
            author=self.author,
            is_published=is_published,
        )

    def test_draft_post_cannot_be_opened(self):
        draft = self.make_post('christmas-sale', is_published=False)
        response = self.client.get(draft.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_reply_to_reply_stays_in_same_thread(self):
        post = self.make_post('best-fantasy-books')
        maria = User.objects.create_user('maria', 'maria@example.com', PASSWORD)
        ivan = User.objects.create_user('ivan', 'ivan@example.com', PASSWORD)
        top = Comment.objects.create(post=post, user=maria, content='Great list!')
        reply = Comment.objects.create(post=post, user=ivan, content='I agree.', parent=top)
        self.client.force_login(maria)
        response = self.client.post(post.get_absolute_url(), {'content': 'Thank you!', 'reply_to': reply.pk})
        new_comment = Comment.objects.get(content='Thank you!')
        self.assertEqual(new_comment.parent, top)
        self.assertRedirects(
            response,
            f'{post.get_absolute_url()}#comment-{new_comment.pk}',
            fetch_redirect_response=False,
        )
