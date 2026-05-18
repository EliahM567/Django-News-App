from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

# Models
from .models import Publisher

# Create your views here.

# List of all Publishers
@login_required
def publishers_list(request):
    publishers = Publisher.objects.all()
    return render(request, "publications/publishers_list.html", {
        "publishers": publishers
    })


# Create Publishers
@login_required
def create_publisher(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        Publisher.objects.create(
            name=name,
            description=description
        )

        return redirect("publishers_list")

    return render(request, "publications/create_publisher.html")