
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProfileForm, PostForm
from .models import (
    Club, Profile, Post, Event, Announcement,
    RegisteredStudent, StaffAdmin, ClubLeadership, ClubMember, BlogPost,
)
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm, PostForm, StudentSignUpForm, StaffSignUpForm,ClubpediaLoginForm
from django.contrib import messages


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
    # Featured clubs (fall back to all clubs if none marked featured)
    featured_clubs = Club.objects.filter(is_featured=True)[:6]
    if not featured_clubs:
        featured_clubs = Club.objects.all()[:6]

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
        "total_members": Profile.objects.count(),
        "upcoming_events": Event.objects.filter(date_time__gte=timezone.now()).count(),
        "active_leaders": Club.objects.exclude(leader__isnull=True).values("leader").distinct().count(),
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


def event_list(request):
    from django.utils import timezone
    events = Event.objects.filter(date_time__gte=timezone.now()).select_related("club")
    return render(request, "tutorialapp/event_list.html", {"events": events})

def announcement_list(request):
    announcements = Announcement.objects.all()

    return render(request, 'tutorialapp/announcement_list.html', {
        'announcements': announcements
    })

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

def login_view(request):
    if request.user.is_authenticated:
        return redirect("post_login_redirect")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, "tutorialapp/login.html", {
                "error": "Invalid username or password.",
            })

        login(request, user)
        return redirect("post_login_redirect")

    return render(request, "tutorialapp/login.html")


def post_login_redirect(request):
    if not request.user.is_authenticated:
        return redirect("login")
        # Staff admin
    if hasattr(request.user, "staff_profile"):
        return redirect("admin:index")
    student = getattr(request.user, "student", None)
    if not student:
        logout(request)
        return render(request, "tutorialapp/login.html", {
            "error": "Your account is not linked to a Registered Student profile.",
        })

    # Any approved member of ClubLeadership goes to leader_home
    is_approved_leadership = ClubLeadership.objects.filter(
        student=student, approved=True
    ).exists()
    if is_approved_leadership:
        return redirect("leader_home")

    # Normal student
    return redirect("student_home")


def logout_view(request):
    logout(request)
    return redirect("login")


# ─────────────────────────────────────────────
# CLUB LEADERSHIP PORTAL (Leader + other roles)
# ─────────────────────────────────────────────
@login_required
def leader_home(request):
    student = getattr(request.user, "student", None)
    if not student:
        return redirect("login")

    all_roles = ClubLeadership.objects.filter(
        student=student, approved=True
    ).select_related("club")

    if not all_roles.exists():
        messages.error(request, "You do not have club leadership permissions.")
        return redirect("student_home")

    # Only actual "leader" role can see/approve pending membership requests
    leader_only_roles = all_roles.filter(role="leader")
    clubs_led = [lr.club for lr in leader_only_roles]

    pending_requests = ClubMember.objects.filter(
        club__in=clubs_led, status="pending"
    ).select_related("student", "club")

    is_main_leader = leader_only_roles.exists()

    context = {
        "student": student,
        "all_roles": all_roles,
        "is_main_leader": is_main_leader,
        "pending_requests": pending_requests,
    }
    return render(request, "tutorialapp/leader_home.html", context)


@login_required
def approve_member(request, member_id):
    student = getattr(request.user, "student", None)
    membership = get_object_or_404(ClubMember, pk=member_id, status="pending")

    is_leader = ClubLeadership.objects.filter(
        student=student, club=membership.club, approved=True, role="leader"
    ).exists()

    if not is_leader:
        messages.error(request, "Only the club leader can approve members.")
        return redirect("leader_home")

    if request.method == "POST":
        membership.status = "approved"
        membership.save()
        club = membership.club
        club.member_count = ClubMember.objects.filter(
            club=club, status="approved"
        ).count()
        club.save()
        messages.success(request, f"Approved {membership.student.name}.")
        return redirect("leader_home")

    return render(request, "tutorialapp/member_action.html", {
        "membership": membership,
        "action": "approve",
    })


@login_required
def deny_member(request, member_id):
    student = getattr(request.user, "student", None)
    membership = get_object_or_404(ClubMember, pk=member_id, status="pending")

    is_leader = ClubLeadership.objects.filter(
        student=student, club=membership.club, approved=True, role="leader"
    ).exists()

    if not is_leader:
        messages.error(request, "Only the club leader can deny members.")
        return redirect("leader_home")

    if request.method == "POST":
        membership.status = "rejected"
        membership.save()
        messages.success(request, f"Denied {membership.student.name}.")
        return redirect("leader_home")

    return render(request, "tutorialapp/member_action.html", {
        "membership": membership,
        "action": "deny",
    })


# ─────────────────────────────────────────────
# NORMAL STUDENT HOME PAGE
# ─────────────────────────────────────────────
@login_required
def student_home(request):
    student = getattr(request.user, "student", None)
    if not student:
        return redirect("login")

    memberships = ClubMember.objects.filter(student=student).select_related("club")
    context = {
        "student": student,
        "memberships": memberships,
    }
    return render(request, "tutorialapp/home.html", context)

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("post_login_redirect")

    role = request.POST.get("role") or request.GET.get("role") or "student"

    if request.method == "POST":
        if role == "staff":
            form = StaffSignUpForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Staff Admin account created! Please log in.")
                return redirect("login")
        else:
            form = StudentSignUpForm(request.POST)
            if form.is_valid():
                # Ensure this email/username is not already a StaffAdmin
                email = form.cleaned_data["email"]
                username = form.cleaned_data["username"]
                if StaffAdmin.objects.filter(email__iexact=email).exists() or StaffAdmin.objects.filter(user__username__iexact=username).exists():
                    form.add_error(None, "An account with this email/username already exists as a Staff Admin.")
                else:
                    form.save()
                    messages.success(request, "Student account created! Please log in.")
                    return redirect("login")
    else:
        form = StaffSignUpForm() if role == "staff" else StudentSignUpForm()

    return render(request, "tutorialapp/signup.html", {"form": form, "role": role})