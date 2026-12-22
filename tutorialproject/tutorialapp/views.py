
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProfileForm, PostForm
from .models import Club, Profile, Post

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

def profile_list(request):
    profiles = Profile.objects.select_related("user").order_by("user__username")
    context = {"profiles": profiles}
    return render(request, "tutorialapp/profile_list.html", context)


def post_list(request):
    # select_related("author") loads each post's author
    # in the same database query
    posts = Post.objects.select_related("author")
    context = {"posts": posts}
    return render(request, "tutorialapp/post_list.html", context)


def user_posts(request, user_id):
    author = get_object_or_404(User, pk=user_id)
    posts = author.posts.all()  # reverse access
    context = {"author": author, "posts": posts}
    return render(request, "tutorialapp/user_posts.html", context)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    context = {"post": post}
    return render(request, "tutorialapp/post_detail.html", context)


def post_create(request, user_id):
    author = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  # not saved yet
            post.author = author          # set the foreign key
            post.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm()

    context = {"form": form, "action": "Write", "author": author}
    return render(request, "tutorialapp/post_form.html", context)


def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm(instance=post)

    context = {
        "form": form,
        "action": "Update",
        "author": post.author,
    }
    return render(request, "tutorialapp/post_form.html", context)

def create_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save(commit=False)

            # Attach the logged-in user if the Profile model has a 'user' field
            # and it wasn't set inside ProfileForm itself
            if hasattr(profile, 'user') and profile.user_id is None and request.user.is_authenticated:
                profile.user = request.user

            profile.save()
            return redirect('profile_list')  # change to an existing URL name, or '/' 
    else:
        form = ProfileForm()

    return render(request, 'tutorialapp/create_profile.html', {'form': form})



def home(request):
    featured_clubs = Club.objects.filter(is_featured=True)[:6]
    if not featured_clubs:
        featured_clubs = Club.objects.all()[:6]

    categories = [
        {"key": "tech", "label": "Technology", "icon": "💻"},
        {"key": "sports", "label": "Sports", "icon": "🏆"},
        {"key": "arts", "label": "Arts & Culture", "icon": "🎨"},
        {"key": "academic", "label": "Academic", "icon": "📚"},
        {"key": "volunteer", "label": "Volunteering", "icon": "🤝"},
    ]

    context = {
        "featured_clubs": featured_clubs,
        "categories": categories,
        "total_clubs": Club.objects.count(),
        "total_members": Profile.objects.count(),
        "total_posts": Post.objects.count(),
        "recent_posts": Post.objects.select_related("author")[:3],
    }
    return render(request, "tutorialapp/home.html", context)


def club_list(request):
    category = request.GET.get("category")
    clubs = Club.objects.all()
    if category:
        clubs = clubs.filter(category=category)

    context = {
        "clubs": clubs,
        "selected_category": category,
    }
    return render(request, "tutorialapp/club_list.html", context)


