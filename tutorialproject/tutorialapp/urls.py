from django.urls import path
from . import views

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
    path("events/", views.event_list, name="event_list"),
    path("announcements/", views.announcement_list, name="announcement_list"),
    path("students/", views.student_list, name="student_list"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("staff/", views.staff_list, name="staff_list"),
    path("leadership/", views.leadership_list, name="leadership_list"),
    path("members/", views.member_list, name="member_list"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog/<int:pk>/", views.blog_detail, name="blog_detail"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("redirect/", views.post_login_redirect, name="post_login_redirect"),
    path("leader/home/", views.leader_home, name="leader_home"),
    path("leader/approve/<int:member_id>/", views.approve_member, name="approve_member"),
    path("leader/deny/<int:member_id>/", views.deny_member, name="deny_member"),
    path("student/home/", views.student_home, name="student_home"),
    path("signup/", views.signup_view, name="signup"),
    path("my-profile/", views.my_profile, name="my_profile"),
    path("clubs/<int:pk>/", views.club_detail, name="club_detail"),
    path("clubs/<int:club_id>/join/", views.join_club, name="join_club"),
    path("membership/<int:membership_id>/leave/", views.leave_club, name="leave_club"),
    path("leader/events/create/", views.leader_create_event, name="leader_create_event"),
    path("leader/announcements/create/", views.leader_create_announcement, name="leader_create_announcement"),
    path("my-profile/edit/", views.edit_profile, name="edit_profile"),
    path("notifications/", views.notifications_list, name="notifications_list"),
]
