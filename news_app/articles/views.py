# Django
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.db.models import Q

# Models
from .models import Article, Newsletter
from subscriptions.models import Subscription
from publications.models import Publisher

# Create your views here.

# Home
def home(request):

    filter_type = request.GET.get("filter", "all")
    query = request.GET.get("q", "")

    articles = Article.objects.filter(
        approved=True
    ).order_by("-created_at")

    newsletters = Newsletter.objects.all().order_by("-created_at")

    subscribed_journalists = []
    subscribed_publishers = []

    # Reader subscriptions
    if request.user.is_authenticated and request.user.role == "reader":

        subscriptions = Subscription.objects.filter(user=request.user)

        subscribed_journalists = subscriptions.filter(
            journalist__isnull=False
        ).values_list("journalist_id", flat=True)

        subscribed_publishers = subscriptions.filter(
            publisher__isnull=False
        ).values_list("publisher_id", flat=True)

    # Search (applies to articles only)
    if query:
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(author__user__username__icontains=query) |
            Q(publisher__name__icontains=query)
        ).distinct()

        newsletters = newsletters.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(author__user__username__icontains=query)
        ).distinct()

    if filter_type == "subscriptions":

        articles = articles.filter(
            Q(author_id__in=subscribed_journalists) |
            Q(publisher_id__in=subscribed_publishers)
        ).distinct()

    elif filter_type == "independent":

        articles = articles.filter(
            publisher__isnull=True
        )

    elif filter_type == "newsletters":
        articles = Article.objects.none()

    return render(request, "articles/home.html", {
        "articles": articles,
        "newsletters": newsletters,
        "subscribed_journalists": subscribed_journalists,
        "subscribed_publishers": subscribed_publishers,
        "current_filter": filter_type,
        "query": query
    })


# Check roles
def is_editor(user):
    return user.role == "editor" or user.groups.filter(name="Editor").exists()


def is_journalist(user):
    return user.role == "journalist"


# Create an article
@login_required
@user_passes_test(is_journalist)
def create_article(request):
    publishers = Publisher.objects.all()

    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        publisher_id = request.POST.get("publisher")

        if not hasattr(request.user, "journalist_profile"):
            raise PermissionDenied("No journalist profile found")

        journalist = request.user.journalist_profile

        # Optional publishers
        publisher = None
        if publisher_id:
            publisher = Publisher.objects.get(id=publisher_id)

        Article.objects.create(
            title=title,
            content=content,
            author=journalist,
            publisher=publisher
        )

        return redirect("home")

    return render(request, "articles/create_article.html", {
        "publishers": publishers
    })


# Edit an article
@login_required
def edit_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    user = request.user

    # Editors can edit anything
    if user.role == "editor":
        pass

    # Journalists can only edit their own articles
    elif user.role == "journalist":
        if article.author.user != user:
            raise PermissionDenied("You can only edit your own articles")

    else:
        raise PermissionDenied("You do not have permission")

    if request.method == "POST":
        article.title = request.POST.get("title")
        article.content = request.POST.get("content")
        article.save()
        return redirect("home")

    return render(request, "articles/edit_article.html", {"article": article})


# Delete an article
@login_required
def delete_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    user = request.user

    # Editors can delete anything
    if user.role == "editor":
        pass

    # Journalists can only delete their own articles
    elif user.role == "journalist":
        if article.author.user != user:
            raise PermissionDenied("You can only delete your own articles")

    else:
        raise PermissionDenied("You do not have permission")

    if request.method == "POST":
        article.delete()
        return redirect("home")

    return render(request, "articles/delete_article.html", {"article": article})


# View full articles
def article_detail(request, id):

    article = Article.objects.get(id=id)

    return render(request, "articles/article_detail.html", {
        "article": article
    })


# Journalists can view their created articles
@login_required
def my_articles(request):
    if request.user.role != "journalist":
        return render(request, "403.html", status=403)

    articles = Article.objects.filter(author=request.user.journalist_profile)

    return render(request, "articles/my_articles.html", {
        "articles": articles
    })


# Editor features (Approve)
@login_required
@user_passes_test(is_editor)
def pending_articles(request):
    articles = Article.objects.filter(approved=False)
    return render(request, "articles/pending_articles.html", {"articles": articles})


@login_required
@user_passes_test(is_editor)
def approve_article(request, article_id):
    '''
        Approves an article submitted by a journalist.
        Only editors are allowed to approve articles.
    '''
    article = get_object_or_404(Article, id=article_id)

    article.approved = True
    article.save()

    return redirect("pending_articles")


# Editors can view all articles and edit or delete them
@login_required
def all_articles(request):
    '''
        Editors view all created articles and
        will be able to edit/delete them.
    '''

    if request.user.role != "editor":
        raise PermissionDenied("Only editors can access this page")

    articles = Article.objects.all().order_by("-created_at")

    return render(
        request,
        "articles/all_articles.html",
        {
            "articles": articles
        }
    )


# Create a newsletter
@login_required
def create_newsletter(request):
    '''
        Journalists are able to create a newsletter,
        add a title and description and add articles
        to the newsletter.
    '''
    if request.user.role != "journalist":
        raise PermissionDenied("Only journalists can create newsletters")

    articles = Article.objects.filter(approved=True)

    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        selected_articles = request.POST.getlist("articles")

        newsletter = Newsletter.objects.create(
            title=title,
            description=description,
            author=request.user.journalist_profile
        )

        newsletter.articles.set(selected_articles)
        newsletter.save()

        return redirect("home")

    return render(request, "newsletters/create_newsletter.html", {
        "articles": articles
    })


# View newsletter details
def newsletter_detail(request, newsletter_id):

    newsletter = get_object_or_404(
        Newsletter,
        id=newsletter_id
    )

    return render(request, "articles/newsletter_detail.html", {
        "newsletter": newsletter
    })


# Editors can view all newsletters
@login_required
def all_newsletters(request):
    if request.user.role != "editor":
        raise PermissionDenied("Only editors can access this page")

    newsletters = Newsletter.objects.all()

    return render(request, "newsletters/all_newsletters.html", {
        "newsletters": newsletters
    })


# Journalists can view their own newsletters
@login_required
def my_newsletters(request):
    if request.user.role != "journalist":
        raise PermissionDenied("Only journalists can view their own newsletters")

    newsletters = Newsletter.objects.filter(
        author=request.user.journalist_profile
    )

    return render(request, "newsletters/my_newsletters.html", {
        "newsletters": newsletters
    })


# Editors and journalists (if they own it) can edit newsletters
@login_required
def edit_newsletter(request, newsletter_id):
    '''
        Allows the editing of a newsletter.
        Editors can edit any newsletter, 
        Journalists can edit their own newsletters.
    '''

    newsletter = get_object_or_404(
        Newsletter.objects.select_related("author__user"),
        id=newsletter_id
    )

    # Allow editors or owner journalists
    if (
        request.user.role != "editor"
        and newsletter.author.user != request.user
    ):
        raise PermissionDenied("Not allowed")

    articles = Article.objects.filter(approved=True)

    if request.method == "POST":

        newsletter.title = request.POST.get("title")
        newsletter.description = request.POST.get("description")

        selected_articles = request.POST.getlist("articles")

        newsletter.save()

        newsletter.articles.set(selected_articles)

        if request.user.role == "editor":
            return redirect("all_newsletters")

        return redirect("my_newsletters")

    return render(
        request,
        "newsletters/edit_newsletter.html",
        {
            "newsletter": newsletter,
            "articles": articles
        }
    )


# Editors and journalists (if they own it) can delete newsletters
@login_required
def delete_newsletter(request, newsletter_id):

    newsletter = get_object_or_404(
        Newsletter.objects.select_related("author__user"),
        id=newsletter_id
    )

    # Allow editors OR owner journalist
    if (
        request.user.role != "editor"
        and newsletter.author.user != request.user
    ):
        raise PermissionDenied("Not allowed")

    if request.method == "POST":

        newsletter.delete()

        if request.user.role == "editor":
            return redirect("all_newsletters")

        return redirect("my_newsletters")

    return redirect("home")