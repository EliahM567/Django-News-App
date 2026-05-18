# Django
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail

# Models
from .models import Article
from subscriptions.models import Subscription

from .utils import post_to_x


@receiver(post_save, sender=Article)
def send_article_notification(sender, instance, created, **kwargs):

    # Only send notifications when an article becomes approved
    if not instance.approved:
        return

    subscribers = set()

    # Publisher subscribers
    if instance.publisher:
        pub_subs = Subscription.objects.filter(
            publisher=instance.publisher
        )

        subscribers.update(
            sub.user.email for sub in pub_subs if sub.user.email
        )

    # Journalist subscribers
    if instance.author:
        jour_subs = Subscription.objects.filter(
            journalist=instance.author
        )

        subscribers.update(
            sub.user.email for sub in jour_subs if sub.user.email
        )

    emails = list(subscribers)

    # Send email
    if emails:
        send_mail(
            subject=f"New Article: {instance.title}",
            message=instance.content,
            from_email="no-reply@newsapp.com",
            recipient_list=emails,
            fail_silently=True,
        )

    # Only post to X when an article is updated
    if not created:
        try:
            post_to_x(instance)
        except Exception:
            pass