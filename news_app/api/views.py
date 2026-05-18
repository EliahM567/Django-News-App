from django.shortcuts import render

# REST framework
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

# Serializers
from .serializers import (
    ArticleSerializer,
    NewsletterSerializer,
    PublisherSerializer,
    JournalistSerializer,
    SubscriptionSerializer
)

# Models
from articles.models import Article, Journalist, Newsletter
from publications.models import Publisher
from subscriptions.models import Subscription

# Create your views here.

class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    permission_classes = [IsAuthenticated]


class JournalistViewSet(viewsets.ModelViewSet):
    queryset = Journalist.objects.all()
    serializer_class = JournalistSerializer
    permission_classes = [IsAuthenticated]


class ArticleViewSet(viewsets.ModelViewSet):
    """
        API endpoints for managing articles.
        Supports create, update, delete, and approval actions.
    """
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        # Readers can only see approved articles
        if user.role == "reader":
            return Article.objects.filter(approved=True)

        # Editors can see everything
        if user.role == "editor":
            return Article.objects.all()

        # Journalists can see approved articles and their own articles
        if user.role == "journalist":
            return Article.objects.filter(
                approved=True
            ) | Article.objects.filter(
                author=user.journalist_profile
            )

        return Article.objects.none()

    def perform_create(self, serializer):
        if self.request.user.role != "journalist":
            raise PermissionDenied("Only journalists can create articles")

        journalist = self.request.user.journalist_profile
        serializer.save(author=journalist)

    def perform_update(self, serializer):
        user = self.request.user
        article = self.get_object()

        # Editors can edit anything
        if user.role == "editor":
            serializer.save()
            return

        # Journalists can only edit own articles
        if user.role == "journalist" and article.author.user == user:
            serializer.save()
            return

        raise PermissionDenied("You do not have permission to edit this article")

    def perform_destroy(self, instance):
        user = self.request.user

        # Editors can delete anything
        if user.role == "editor":
            instance.delete()
            return

        # Journalist can only delete their own articles
        if user.role == "journalist" and instance.author.user == user:
            instance.delete()
            return

        raise PermissionDenied("You do not have permission to delete this article")
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):

        if request.user.role != "editor":
            raise PermissionDenied(
                "Only editors can approve articles"
            )

        article = self.get_object()
        article.approved = True
        article.save()

        return Response({
            "message": "Article approved"
        })
        

class NewsletterViewSet(viewsets.ModelViewSet):
    '''
        API endpoints for managing newsletters.
        Supports create, update and delete.
    '''
    queryset = Newsletter.objects.all()
    serializer_class = NewsletterSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        user = self.request.user

        # CREATE
        if self.action == "create":
            if user.role != "journalist":
                raise PermissionDenied("Only journalists can create newsletters")

        # UPDATE / DELETE
        if self.action in ["update", "partial_update", "destroy"]:
            newsletter = self.get_object()
            if user.role != "editor" and newsletter.author.user != user:
                raise PermissionDenied("Not allowed")

        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user.journalist_profile)

    def perform_update(self, serializer):
        serializer.save()


class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
def subscribed_articles(request):
    user = request.user

    articles = Article.objects.none()

    # Publisher subscriptions
    if hasattr(user, "subscribed_publishers"):
        for pub in user.subscribed_publishers.all():
            articles = articles | Article.objects.filter(publisher=pub)

    # Journalist subscriptions
    if hasattr(user, "subscribed_journalists"):
        for j in user.subscribed_journalists.all():
            articles = articles | Article.objects.filter(author=j)

    articles = articles.filter(approved=True).distinct()

    serializer = ArticleSerializer(articles, many=True)
    return Response(serializer.data)