# Django
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

# Models
from articles.models import Journalist
from publications.models import Publisher
from subscriptions.models import Subscription

# Create your views here.

# Subscribe to Journalists
@login_required
def subscribe_journalist(request, journalist_id):
    '''
        Allows reader to subscribe to journalists.
    '''

    journalist = get_object_or_404(Journalist, id=journalist_id)

    Subscription.objects.get_or_create(
        user=request.user,
        journalist=journalist
    )

    return redirect("home")


# Subscribe to Publishers
@login_required
def subscribe_publisher(request, publisher_id):
    '''
        Allows reader to subscribe to publisher.
    '''

    publisher = get_object_or_404(Publisher, id=publisher_id)

    Subscription.objects.get_or_create(
        user=request.user,
        publisher=publisher
    )

    return redirect("home")


# Manage Subscriptions
@login_required
def my_subscriptions(request):
    '''
    Allows users to view their subscriptions.
    '''

    if request.user.role != "reader":
        raise PermissionDenied("Only readers can view subscriptions")

    subscriptions = Subscription.objects.filter(user=request.user)

    return render(request, "subscriptions/my_subscriptions.html", {
        "subscriptions": subscriptions
    })


# Unsubscribe
@login_required
def unsubscribe_journalist(request, journalist_id):
    '''
        Allows readers to unsubscribe from journalists.
    '''

    if request.user.role != "reader":
        raise PermissionDenied()

    Subscription.objects.filter(
        user=request.user,
        journalist_id=journalist_id
    ).delete()

    return redirect("my_subscriptions")


@login_required
def unsubscribe_publisher(request, publisher_id):
    '''
        Allows readers to unsubscribe from publishers.
    '''

    if request.user.role != "reader":
        raise PermissionDenied()

    Subscription.objects.filter(
        user=request.user,
        publisher_id=publisher_id
    ).delete()

    return redirect("my_subscriptions")
