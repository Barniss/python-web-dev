from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Post

class ProfileForm(forms.ModelForm):
       class Meta:
              model = Profile
              fields = ["bio", "location", "birth_date"]
              widgets = {
                     # shows a calendar picker instead of a plain
                     "birth_date": forms.DateInput(attrs={"type": "date"})
}

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # "author" is left out: the view sets it from the URL
        fields = ["title", "content"]
        
class PostWithAuthorForm(PostForm):
    # used when the URL does not say who the author is,
    # so the author is picked from a dropdown instead
    class Meta(PostForm.Meta):
        fields = ["author", "title", "content"]


class UserCreateForm(UserCreationForm):
    # UserCreationForm adds the two password fields, checks that
    # they match, and hashes the password when saving
    class Meta:
        model = User
        fields = ["username", "email"]
