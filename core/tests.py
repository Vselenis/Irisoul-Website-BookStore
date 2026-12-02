from unittest import mock

from django.templatetags.static import static
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .views import HomeView

# Create your tests here.

EMPTY_SECTIONS = {
    'home_bundles': [],
    'discover_books': [],
    'discover_games': [],
    'december_deals':[],
    'latest_posts': [],
}


class HomePageTests(SimpleTestCase):
    def setUp(self):
        patcher = mock.patch.object(HomeView, 'get_sections', return_value=EMPTY_SECTIONS)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_root_url_renders_home_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response,'core/home.html')
        self.assertTemplateUsed(response,'base.html')
        self.assertTemplateUsed(response,'partials/header.html')
        self.assertTemplateUsed(response,'partials/footer.html')


    def test_home_url_redirects_to_root(self):
        response = self.client.get('/home/')
        self.assertRedirects(response, reverse('core:home'), status_code= 301)

    def test_home_url_without_slash_redirects(self):
        response = self.client.get('/home')
        self.assertRedirects(response, '/home/', status_code=301,target_status_code=301)

    def test_page_uses_static_assets_and_home_links(self):
        response = self.client.get(reverse('core:home'))
        self.assertContains(response,static('css/style.css'))
        self.assertContains(response,static('js/custom.js'))
        self.assertContains(response,static('images/logo.png'))
        self.assertContains(response,'href="{}"'.format(reverse('core:home')))
