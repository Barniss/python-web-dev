from django.urls import path
from . import views

urlpatterns = [
       path("", views.home, name="home"),

       # One-to-One: User <-> Profile
       path("users/", views.user_list, name="user_list"),
        # Create a user and their profile together
       path("profile/add/", views.profile_add, name="profile_add"),
       path("profile/create/<int:user_id>/", views.profile_create, name="profile_create"),
       path("profile/<int:pk>/", views.profile_detail, name="profile_detail"),
       path("profile/<int:pk>/update/",  views.profile_update, name="profile_update"),
       path("profile/<int:pk>/delete/",  views.profile_delete, name="profile_delete"),
           # All posts, newest first
    path("posts/", views.post_list, name="post_list"),
    
    # Write a post, choosing the author in the form
    path("posts/add/", views.post_add, name="post_add"),
    
    # One user's posts
    path("users/<int:user_id>/posts/", views.user_posts, name="user_posts"),

    # Write a post for a given user
    path("users/<int:user_id>/posts/add/", views.post_create, name="post_create"),

    # Read one post
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),

    # Update one post
    path("posts/<int:pk>/edit/", views.post_update, name="post_update"),

]
