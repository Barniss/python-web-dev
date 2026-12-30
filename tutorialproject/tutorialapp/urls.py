from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView
urlpatterns = [
       path("", views.home, name="home"),

       # One-to-One: User <-> Profile
       path("users/", views.user_list, name="user_list"),
       path("profile/create/<int:user_id>/", views.profile_create, name="profile_create"),
       path("profile/<int:pk>/", views.profile_detail, name="profile_detail"),
       path("profile/<int:pk>/update/",  views.profile_update, name="profile_update"),
       path("profile/<int:pk>/delete/",  views.profile_delete, name="profile_delete"),
           # All posts, newest first
    path("posts/", views.post_list, name="post_list"),

    # One user's posts
    path("users/<int:user_id>/posts/", views.user_posts, name="user_posts"),

    # Write a post for a given user
    path("users/<int:user_id>/posts/add/", views.post_create, name="post_create"),

    # Read one post
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),

    # Update one post
    path("posts/<int:pk>/edit/", views.post_update, name="post_update"),
    path('create-profile/', views.create_profile, name='create_profile'),
    path("profiles/", views.profile_list, name="profile_list"),
    path("clubs/", views.club_list, name="club_list"),
    # Serves every approved club: a club's page opens as soon as it is approved
    path("clubs/<int:pk>/", views.club_detail, name="club_detail"),
    path("clubs/", views.club_list, name="club_list"),
    path("events/", views.event_list, name="event_list"),
    path("announcements/", views.announcement_list, name="announcement_list"),
    path("students/", views.student_list, name="student_list"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("staff/", views.staff_list, name="staff_list"),
    path("leadership/", views.leadership_list, name="leadership_list"),
    path("members/", views.member_list, name="member_list"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog/<int:pk>/", views.blog_detail, name="blog_detail"),
    #staff register and access paths
    path("staff/register/", views.staff_register, name="staff_register"),
    path("staff/login/", views.StaffLoginView.as_view(), name="staff_login"),
    path("staff/logout/", LogoutView.as_view(next_page="staff_login"), name="staff_logout"),
    path("staff/dashboard/", views.staff_dashboard, name="staff_dashboard"),

]
