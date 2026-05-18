from django.urls import path
from . import views
from .views import create_newsletter, my_articles

urlpatterns = [
    path('', views.home, name='home'),

    # Articles
    path('create/', views.create_article, name='create_article'),
    path('edit/<int:article_id>/', views.edit_article, name='edit_article'),
    path('delete/<int:article_id>/', views.delete_article, name='delete_article'),
    path('pending/', views.pending_articles, name='pending_articles'),
    path('approve/<int:article_id>/', views.approve_article, name='approve_article'),
    path('my-articles/', my_articles, name='my_articles'),
    path("all/", views.all_articles, name="all_articles"),
    path("<int:id>/", views.article_detail, name="article_detail"),

    # Newsletters
    path("newsletters/create/", create_newsletter, name="create_newsletter"),
    path("newsletters/<int:newsletter_id>/", views.newsletter_detail, name="newsletter_detail"),
    path("newsletters/all/", views.all_newsletters, name="all_newsletters"),
    path("newsletters/my/", views.my_newsletters, name="my_newsletters"),
    path("newsletters/edit/<int:newsletter_id>/", views.edit_newsletter, name="edit_newsletter"),
    path("newsletters/delete/<int:newsletter_id>/", views.delete_newsletter, name="delete_newsletter"),
]