from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

# Models
from publications.models import Publisher

User = settings.AUTH_USER_MODEL

# Create your models here.

class Journalist(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='journalist_profile'
    )

    def __str__(self):
        return self.user.username
    

class Article(models.Model):
    '''
        Model for articles.
        Includes title, content, author,
        publisher, approved and created at.
    '''
    title = models.CharField(max_length=255)
    content = models.TextField()

    author = models.ForeignKey(
        Journalist,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def clean(self):
        if not self.author and not self.publisher:
            raise ValidationError(
                "Article must have either a Journalist or a Publisher."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    

class Newsletter(models.Model):
    '''
        Model for newsletters.
        Includes title, description, author,
        articles and created at.
    '''
    title = models.CharField(max_length=255)
    description = models.TextField()

    author = models.ForeignKey(Journalist, on_delete=models.CASCADE)

    articles = models.ManyToManyField(Article)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
