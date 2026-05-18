from django.urls import path
from . import views

urlpatterns = [
    path('', views.publishers_list, name='publishers_list'),
    path('create/', views.create_publisher, name='create_publisher'),
]