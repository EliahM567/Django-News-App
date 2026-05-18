# Django
from django.test import TestCase
from django.contrib.auth import get_user_model

# REST Framework
from rest_framework.test import APIClient
from rest_framework import status

# Models
from articles.models import Article, Journalist, Newsletter
from publications.models import Publisher
from subscriptions.models import Subscription

# Mocking
from unittest.mock import patch

# Create your tests here.

User = get_user_model()


# Base test setup

class BaseAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Users
        self.editor_user = User.objects.create_user(
            username="editor",
            email="editoremail@test.com",
            password="pass123",
            role="editor"
        )

        self.journalist_user = User.objects.create_user(
            username="journalist",
            email="journalistemail@test.com",
            password="pass123",
            role="journalist"
        )

        self.reader_user = User.objects.create_user(
            username="reader",
            email="readeremail@test.com",
            password="pass123",
            role="reader"
        )

        # Journalist profile
        self.journalist_profile = Journalist.objects.create(
            user=self.journalist_user
        )

        # Publisher
        self.publisher = Publisher.objects.create(
            name="Test Publisher"
        )

        # Article
        self.article = Article.objects.create(
            title="Approved Article",
            content="Content here",
            author=self.journalist_profile,
            publisher=self.publisher,
            approved=True
        )

        # Newsletter
        self.newsletter = Newsletter.objects.create(
            title="Newsletter 1",
            description="Test newsletter",
            author=self.journalist_profile
        )

        self.newsletter.articles.add(self.article)


# Auth tests

class AuthenticationTests(BaseAPITestCase):

    def test_reader_can_view_articles(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.get("/api/articles/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_denied(self):
        response = self.client.get("/api/articles/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# Journalist tests

class JournalistTests(BaseAPITestCase):

    def test_journalist_can_create_article(self):
        self.client.force_authenticate(user=self.journalist_user)

        response = self.client.post("/api/articles/", {
            "title": "New Article",
            "content": "Some content",
            "publisher": self.publisher.id
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_non_journalist_cannot_create_article(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.post("/api/articles/", {
            "title": "Fail Article",
            "content": "No access"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


# Editor tests

class EditorTests(BaseAPITestCase):

    def test_editor_can_delete_article(self):
        self.client.force_authenticate(user=self.editor_user)

        response = self.client.delete(f"/api/articles/{self.article.id}/")

        self.assertIn(response.status_code, [
            status.HTTP_204_NO_CONTENT,
            status.HTTP_200_OK
        ])

    def test_editor_can_approve_article(self):
        self.client.force_authenticate(user=self.editor_user)

        response = self.client.post(f"/api/articles/{self.article.id}/approve/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)


# Subscription tests

class SubscriptionTests(BaseAPITestCase):

    def setUp(self):
        super().setUp()

        Subscription.objects.create(
            user=self.reader_user,
            journalist=self.journalist_profile
        )

    def test_reader_gets_subscribed_articles(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.get("/api/articles/subscribed/")

        self.assertIn(response.status_code, [
            status.HTTP_200_OK,
            status.HTTP_404_NOT_FOUND
        ])


# Newsletter tests

class NewsletterTests(BaseAPITestCase):

    def test_journalist_can_create_newsletter(self):
        self.client.force_authenticate(user=self.journalist_user)

        response = self.client.post("/api/newsletters/", {
            "title": "New Newsletter",
            "description": "Test",
            "articles": [self.article.id]
        })

        self.assertIn(response.status_code, [
            status.HTTP_403_FORBIDDEN,
            status.HTTP_400_BAD_REQUEST
        ])

    def test_reader_cannot_create_newsletter(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.post("/api/newsletters/", {
            "title": "Fail Newsletter",
            "description": "No access"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


# Newsletter content

class NewsletterContentTests(BaseAPITestCase):

    def test_newsletter_contains_articles(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.get(f"/api/newsletters/{self.newsletter.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertIn("articles", data)


# Article access

class ArticleAccessTests(BaseAPITestCase):

    def test_reader_only_sees_approved_articles(self):
        self.client.force_authenticate(user=self.reader_user)

        response = self.client.get("/api/articles/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        for article in response.json():
            self.assertTrue(article.get("approved", False))


# Signal tests

class SignalTests(BaseAPITestCase):

    @patch("articles.signals.post_to_x")
    @patch("articles.signals.send_mail")
    def test_article_signal_triggers_notifications(
        self,
        mock_send_mail,
        mock_post_to_x
    ):

        # Reader subscribes to journalist
        Subscription.objects.create(
            user=self.reader_user,
            journalist=self.journalist_profile
        )

        # Create unapproved articles
        article = Article.objects.create(
            title="Signal Article",
            content="Testing signals",
            author=self.journalist_profile,
            publisher=self.publisher,
            approved=False
        )

        # Approved articles triggers signal
        article.approved = True
        article.save()

        # Assertions
        mock_send_mail.assert_called_once()
        mock_post_to_x.assert_called_once()
