from django import forms
from .models import Profile, Post
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post, RegisteredStudent, StaffAdmin, Club, ClubLeadership, ClubMember, Announcement, Event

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

class ClubpediaLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Username"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Password"})
    )

class StudentSignUpForm(UserCreationForm):
    name = forms.CharField(max_length=150, label="Full Name")
    email = forms.EmailField(required=True)
    reg_no = forms.CharField(max_length=30, label="Registration Number")
    school_name = forms.CharField(max_length=150, required=False, label="School / Faculty")

    class Meta:
        model = User
        fields = ["username", "email", "name", "reg_no", "school_name", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_reg_no(self):
        reg_no = self.cleaned_data.get("reg_no")
        if RegisteredStudent.objects.filter(reg_no__iexact=reg_no).exists():
            raise forms.ValidationError("This Registration Number is already registered.")
        return reg_no

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            RegisteredStudent.objects.create(
                user=user,
                reg_no=self.cleaned_data["reg_no"],
                name=self.cleaned_data["name"],
                email=self.cleaned_data["email"],
                school_name=self.cleaned_data["school_name"],
            )
        return user
class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["club", "title", "description", "date_time", "venue", "registration_required"]
        widgets = {
            "date_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["club", "title", "content"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4}),
        }


class ClubForm(forms.ModelForm):
    class Meta:
        model = Club
        fields = ["name", "description", "category", "email", "contact_info", "logo", "creation_date"]
        widgets = {
            "creation_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class StudentProfileEditForm(forms.ModelForm):
    class Meta:
        model = RegisteredStudent
        fields = ["name", "email", "school_name"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Full Name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
            "school_name": forms.TextInput(attrs={"placeholder": "School / Faculty"}),
        }

# tutorialapp/forms.py

