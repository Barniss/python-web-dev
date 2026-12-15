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
]
