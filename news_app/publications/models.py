from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

# Create your models here.

class Publisher(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()

    editors = models.ManyToManyField(User, related_name='editor_publishers', blank=True)
    journalists = models.ManyToManyField(User, related_name='journalist_publishers', blank=True)

    def __str__(self):
        return self.name
