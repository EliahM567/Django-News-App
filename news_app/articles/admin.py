from django.contrib import admin
from .models import Journalist, Article, Newsletter

# Register your models here.
admin.site.register(Journalist)
admin.site.register(Article)
admin.site.register(Newsletter)