# Django
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages

# Models
from .models import User
from articles.models import Journalist

# Create your views here.

# User Signup
def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")

        # Validate the confirmed password
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("signup")

        # Check for existing username
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup")
        
        # Require an email
        if not email:
            messages.error(request, "Email is required")
            return redirect("signup")

        # Check if the email has been used already
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already in use")
            return redirect("signup")

        # Create the user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )

        if role == "journalist":
            Journalist.objects.create(user=user)

        # Login the user
        login(request, user)
        return redirect("home")

    return render(request, "registration/signup.html")