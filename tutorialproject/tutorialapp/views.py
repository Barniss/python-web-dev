
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from .forms import ProfileForm, PostForm, StaffLoginForm, StaffRegistrationForm
from .models import (
    Club, Profile, Post, Event, Announcement,
    RegisteredStudent, StaffAdmin, ClubLeadership, ClubsInCharge, ClubMember, BlogPost,
)

# Pending, rejected and former members are not counted
APPROVED_MEMBERS = Count("members", filter=Q(members__status="approved"), distinct=True)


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


def count_club_leaders():
    """People who lead a club, in any role. Someone leading two clubs counts once."""
    clubs = Club.objects.select_related(
        "leader__student", "club_leader_student"
    ).prefetch_related("leaderships__student")
    people = set()
    for club in clubs:
        for person in club.get_leaders():
            if person["student_id"]:
                people.add(("student", person["student_id"]))
            else:  # the club's leader is a user without a student record
                people.add(("user", club.leader_id))
    return len(people)


def home(request):
    # Featured clubs (fall back to all clubs if none marked featured)
    # Django ignores the model's default ordering when counting, so sort here
    clubs = Club.objects.annotate(approved_members=APPROVED_MEMBERS).order_by("name")
    featured_clubs = clubs.filter(is_featured=True)[:6]
    if not featured_clubs:
        featured_clubs = clubs[:6]

    # Upcoming events (today or later)
    from django.utils import timezone
    upcoming_events = Event.objects.filter(
        date_time__gte=timezone.now()
    ).select_related("club")[:6]

    # Latest announcements
    latest_announcements = Announcement.objects.select_related("club")[:4]

    # Categories with icons
    categories = [
        {"key": "tech", "label": "Technology & Innovation", "icon": "💻"},
        {"key": "sports", "label": "Sports & Recreation", "icon": "🏆"},
        {"key": "business", "label": "Business & Entrepreneurship", "icon": "💼"},
        {"key": "arts", "label": "Arts & Culture", "icon": "🎨"},
        {"key": "environment", "label": "Environment", "icon": "🌱"},
        {"key": "religion", "label": "Religion & Spirituality", "icon": "🕊️"},
        {"key": "academic", "label": "Academic & Professional", "icon": "📚"},
        {"key": "social", "label": "Social & Community Service", "icon": "🤝"},
    ]

    # Statistics
    stats = {
        "total_clubs": Club.objects.count(),
        "total_members": ClubMember.objects.filter(status="approved").values("student").distinct().count(),
        "upcoming_events": Event.objects.filter(date_time__gte=timezone.now()).count(),
        "active_leaders": count_club_leaders(),
    }

    context = {
        "featured_clubs": featured_clubs,
        "upcoming_events": upcoming_events,
        "latest_announcements": latest_announcements,
        "categories": categories,
        "stats": stats,
        "recent_posts": Post.objects.select_related("author")[:3],
    }
    return render(request, "tutorialapp/home.html", context)


def club_list(request):
    category = request.GET.get("category")
    q = request.GET.get("q", "").strip()
    clubs = Club.objects.all()
    if category:
        clubs = clubs.filter(category=category)
    if q:
        clubs = clubs.filter(name__icontains=q)

    context = {
        "clubs": clubs,
        "selected_category": category,
        "search_query": q,
    }
    return render(request, "tutorialapp/club_list.html", context)


def can_view_club_people(user):
    # Student admins are registered students too
    if not user.is_authenticated:
        return False
    return (
        user.is_superuser
        or RegisteredStudent.objects.filter(user=user).exists()
        or is_approved_staff(user)
    )


def club_detail(request, pk):
    from django.utils import timezone
    # Clubs that are pending, rejected or suspended have no page
    club = get_object_or_404(Club, pk=pk, status="approved")
    context = {
        "club": club,
        "upcoming_events": club.events.filter(date_time__gte=timezone.now()),
        "announcements": club.announcements.all()[:5],
        "blog_posts": club.blog_posts.select_related("leader")[:5],
        "can_view_people": can_view_club_people(request.user),
    }
    # Names are only loaded for people who are allowed to see them
    if context["can_view_people"]:
        leaders = club.get_leaders()
        leader_ids = [person["student_id"] for person in leaders if person["student_id"]]
        members = (
            club.members.filter(status="approved")
            .exclude(student_id__in=leader_ids)
            .select_related("student")
        )
        context["leaders"] = leaders
        context["members"] = members[:10]
        context["member_total"] = members.count()
    return render(request, "tutorialapp/club_detail.html", context)


def event_list(request):
    from django.utils import timezone
    events = Event.objects.filter(date_time__gte=timezone.now()).select_related("club")
    return render(request, "tutorialapp/event_list.html", {"events": events})

def announcement_list(request):
    announcements = Announcement.objects.all()

    return render(request, 'tutorialapp/announcement_list.html', {
        'announcements': announcements
    })
# these views should be accessible by only admins 
def student_list(request):
    students = RegisteredStudent.objects.all()
    return render(request, "tutorialapp/student_list.html", {"students": students})


def student_detail(request, pk):
    student = get_object_or_404(RegisteredStudent, pk=pk)
    return render(request, "tutorialapp/student_detail.html", {"student": student})


def staff_list(request):
    staff = StaffAdmin.objects.all()
    return render(request, "tutorialapp/staff_list.html", {"staff": staff})


def leadership_list(request):
    leaderships = ClubLeadership.objects.select_related("student", "club")
    return render(request, "tutorialapp/leadership_list.html", {"leaderships": leaderships})


def member_list(request):
    members = ClubMember.objects.select_related("student", "club")
    return render(request, "tutorialapp/member_list.html", {"members": members})


def blog_list(request):
    posts = BlogPost.objects.select_related("leader", "club")
    return render(request, "tutorialapp/blog_list.html", {"blog_posts": posts})


def blog_detail(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    return render(request, "tutorialapp/blog_detail.html", {"post": post})

#register and access as staff admin
def staff_register(request):
    if request.method == "POST":
        form = StaffRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Registration received. You can log in once an administrator approves you.",
            )
            return redirect("staff_login")
    else:
        form = StaffRegistrationForm()
    return render(request, "tutorialapp/staff_register.html", {"form": form})


class StaffLoginView(LoginView):
    template_name = "tutorialapp/staff_login.html"
    authentication_form = StaffLoginForm
    next_page = reverse_lazy("staff_dashboard")


def is_approved_staff(user):
    return user.is_authenticated and StaffAdmin.objects.filter(user=user, approved=True).exists()


# Checked on every visit, so revoking approval takes effect immediately
@user_passes_test(is_approved_staff, login_url="staff_login")
def staff_dashboard(request):
    staff = request.user.staff_profile
    clubs = (
        Club.objects.filter(supervisors__staff_supervisor=staff)
        .select_related("leader__student", "club_leader_student")
        .prefetch_related("leaderships__student")
        .annotate(approved_members=APPROVED_MEMBERS)
        .order_by("name")
    )
    context = {
        "staff": staff,
        "clubs": clubs,
    }
    return render(request, "tutorialapp/staff_dashboard.html", context)