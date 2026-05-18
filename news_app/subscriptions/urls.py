from django.urls import path
from . import views

urlpatterns = [
    path("journalist/<int:journalist_id>/", views.subscribe_journalist, name="subscribe_journalist"),
    path("publisher/<int:publisher_id>/", views.subscribe_publisher, name="subscribe_publisher"),
    path("my/", views.my_subscriptions, name="my_subscriptions"),
    path("unsubscribe/journalist/<int:journalist_id>/", views.unsubscribe_journalist, name="unsubscribe_journalist"),
    path("unsubscribe/publisher/<int:publisher_id>/", views.unsubscribe_publisher, name="unsubscribe_publisher"),
]
