
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProfileForm
from .models import Profile

# Create your views here.

def home(request):
       return render(request, "tutorialapp/home.html")

def user_list(request):
       # select_related("profile") loads each user's profile
       # in the same database query
       users = User.objects.select_related("profile")
       users = users.order_by("username")
       return render(request, "tutorialapp/user_list.html", {"users": users})

def profile_create(request, user_id):
       user = get_object_or_404(User, pk=user_id)
       if hasattr(user, "profile"): # one user, one profile only

              return redirect("profile_detail", pk=user.profile.pk)
       if request.method == "POST":
              form = ProfileForm(request.POST)
              if form.is_valid():
             
                     profile = form.save(commit=False)   # not saved yet
                     profile.user = user                 # link to the user
                     profile.save()
                     return redirect("profile_detail", pk = profile.pk)
       else:
              form = ProfileForm()
             
              context = {"form": form, "action": "Create", "owner": user}
              return render(request, "tutorialapp/profile_form.html", context)

def profile_detail(request, pk):
       profile = get_object_or_404(Profile, pk=pk)
       context = {"profile": profile}
       return render(request, "tutorialapp/profile_detail.html", context)

def profile_update(request, pk):
       profile = get_object_or_404(Profile, pk=pk)
       if request.method == "POST":

              form = ProfileForm(request.POST, instance=profile)
              if form.is_valid():
                     form.save()
                     return redirect("profile_detail", pk=profile.pk)
       else:
              form = ProfileForm(instance=profile)
              context = {"form": form, "action": "Update", "owner": profile.user}
              return render(request, "tutorialapp/profile_form.html", context)

def profile_delete(request, pk):
       profile = get_object_or_404(Profile,  pk=pk)
       if request.method == "POST":

              profile.delete()
              return redirect("user_list")
       context = {"profile": profile}
       return render(request, "tutorialapp/profile_delete.html", context)


