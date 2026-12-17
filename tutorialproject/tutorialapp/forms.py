from django import forms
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

# tutorialapp/forms.py

