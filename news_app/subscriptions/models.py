# Django
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

# Models
from publications.models import Publisher
from articles.models import Journalist

User = settings.AUTH_USER_MODEL

# Create your models here.

class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    journalist = models.ForeignKey(
        Journalist,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.publisher:
            return f"{self.user} -> {self.publisher}"
        if self.journalist:
            return f"{self.user} -> {self.journalist}"
        return f"{self.user} -> No target"

    # Validation
    def clean(self):
        if not self.publisher and not self.journalist:
            raise ValidationError("Subscription must have a publisher or a journalist.")

        if self.publisher and self.journalist:
            raise ValidationError("Subscription cannot have both a publisher and a journalist.")

    # Enforce the validation
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)