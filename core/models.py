from django.core.validators import RegexValidator
from django.db import models

# Create your models here.

class ContactMessage(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(
        max_length=20,
        blank=True,
        validators=[RegexValidator(
            r'^[0-9+()\- ]{6,20}$',
            'Enter a valid phone number: 6 to 20 characters, using digits, spaces and + - ( ).',
        )],
    )
    message = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} - {self.email}'

class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active= models.BooleanField(default=True)
    created_at= models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name ='newsletter subscriber'

    def __str__(self):
        return self.email

    def clean(self):
        super().clean()
        self.email = self.email.strip().lower()