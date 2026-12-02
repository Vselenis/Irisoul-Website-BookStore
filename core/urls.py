from django.urls import path
from django.views.generic import RedirectView

from .views import HomeView, AboutView, TermsPrivacyView,ContactView,NewsletterSubscribeView

app_name = 'core'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('home/', RedirectView.as_view(pattern_name='core:home', permanent=True), name='home-redirect'),
    path('about-us/', AboutView.as_view(), name='about'),
    path('terms-and-privacy/', TermsPrivacyView.as_view(), name='terms-privacy'),
    path('contact-us/', ContactView.as_view(), name='contact'),
    path('newsletter/subscribe/', NewsletterSubscribeView.as_view(), name='newsletter-subscribe'),
]
