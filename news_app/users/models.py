from django.db import models
from django.contrib.auth.models import AbstractUser

# Models
from publications.models import Publisher
from articles.models import Journalist

# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = (
        ('reader', 'Reader'),
        ('journalist', 'Journalist'),
        ('editor', 'Editor'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Reader subscriptions
    subscribed_publishers = models.ManyToManyField(
        Publisher,
        blank=True
    )

    subscribed_journalists = models.ManyToManyField(
        'articles.Journalist',
        blank=True,
        related_name='subscribers'
    )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Clear the invalid fields based on role
        if self.role != 'reader':
            self.subscribed_publishers.clear()
            self.subscribed_journalists.clear()