from django.shortcuts import render
from django.views.generic import TemplateView, CreateView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.http import JsonResponse
from django.views import View
from django.views.generic import CreateView

from blog.models import Post
from products.models import Product, promo_active_q

from .forms import ContactForm, NewsletterForm
from .models import Subscriber

from .emails import send_contact_emails, send_newsletter_email
# Create your views here.

class HomeView(TemplateView):
    template_name = 'core/home.html'
    section_size = 8
    news_count = 4

    def get_not_on_sale(self, product_type):
        return list(
            Product.objects.filter(product_type=product_type,bundle__isnull = True)
            .exclude(promo_active_q(timezone.localdate()))
            .select_related('bundle')
            .order_by('?')[:self.section_size]
        )

    def get_sections(self):
        return {
            'home_bundles': list(Product.objects.bundles().available().select_related('bundle').order_by('-created_at')),
            'discover_books': self.get_not_on_sale(Product.ProductType.BOOK),
            'discover_games': self.get_not_on_sale(Product.ProductType.BOARD_GAME),
            'december_deals': list(
                Product.objects.deals()
                .select_related('bundle', 'book')
                .prefetch_related('categories','book__authors')
                .order_by('?')[:self.section_size]
            ),
            'latest_posts': list(Post.objects.published().order_by('?')[:self.news_count]),
        }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_sections())
        return context


class AboutView(TemplateView):
    template_name = 'core/about.html'


class TermsPrivacyView(TemplateView):
    template_name = 'core/terms_privacy.html'


class ContactView(SuccessMessageMixin, CreateView):
    form_class = ContactForm
    template_name = 'core/contact.html'
    success_url = reverse_lazy('core:contact')
    success_message = 'Thank you, your message has been sent.'

    def form_valid(self, form):
        response = super().form_valid(form)
        send_contact_emails(self.object)
        return response

class NewsletterSubscribeView(View):
    http_method_names = ['post']

    def post(self, request):
        form = NewsletterForm({'email':request.POST.get('dzEmail', '')})

        if not form.is_valid():
            return JsonResponse({'status': 0, 'msg': 'Please enter a valid email address.'})
        subscriber, created =Subscriber.objects.get_or_create(email=form.cleaned_data['email'].lower())

        if not created and subscriber.is_active:
            return JsonResponse({'status': 1, 'msg': 'You are already subscribed.'})

        if not subscriber.is_active:
            subscriber.is_active=True
            subscriber.save(update_fields=['is_active'])
            send_newsletter_email(subscriber.email)
        return JsonResponse({'status': 1, 'msg': 'Thank you for subscribing!'})

