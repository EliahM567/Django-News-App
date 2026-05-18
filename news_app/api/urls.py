from rest_framework.routers import DefaultRouter
from .views import *
from .views import subscribed_articles, NewsletterViewSet
from django.urls import path

router = DefaultRouter()
router.register(r'publishers', PublisherViewSet)
router.register(r'journalists', JournalistViewSet)
router.register(r'articles', ArticleViewSet)
router.register(r'newsletters', NewsletterViewSet)
router.register(r'subscriptions', SubscriptionViewSet)

urlpatterns = router.urls + [
    path('articles/subscribed/', subscribed_articles, name="subscribed_articles"),
]