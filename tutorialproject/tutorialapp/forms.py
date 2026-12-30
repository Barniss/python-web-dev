from django import forms
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from .models import Club, Profile, Post, StaffAdmin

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

class StaffRegistrationForm(UserCreationForm):
    # UserCreationForm already provides username, password1 and password2
    name = forms.CharField(max_length=150, label="Full name")
    emp_id = forms.CharField(max_length=30, label="Employee ID")
    email = forms.EmailField()
    school_name = forms.CharField(max_length=150, required=False, label="School")

    field_order = [
        "name", "emp_id", "email", "school_name",
        "username", "password1", "password2",
    ]

    def clean_emp_id(self):
        emp_id = self.cleaned_data["emp_id"]
        if StaffAdmin.objects.filter(emp_id__iexact=emp_id).exists():
            raise ValidationError("This employee ID is already registered.")
        return emp_id

    @transaction.atomic  # save both the User and the StaffAdmin, or neither
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.save()
        StaffAdmin.objects.create(
            user=user,
            name=self.cleaned_data["name"],
            emp_id=self.cleaned_data["emp_id"],
            email=self.cleaned_data["email"],
            school_name=self.cleaned_data["school_name"],
        )  # approved stays False until an admin approves it
        return user


class StaffLoginForm(AuthenticationForm):
    # Django calls this only after the username and password are correct
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        staff = StaffAdmin.objects.filter(user=user).first()
        if staff is None:
            raise ValidationError("This account is not a staff admin account.")
        if not staff.approved:
            raise ValidationError("Your account is still waiting for approval.")


class ClubsInChargeForm(forms.ModelForm):
    # Used by the admin only, which fills in the model and fields itself
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The admin leaves this field out for users with view-only permission
        if "club_supervised" in self.fields:
            # Offer approved clubs only, plus the club already saved on this row
            # in case it was suspended after it was assigned
            self.fields["club_supervised"].queryset = Club.objects.filter(
                Q(status="approved") | Q(pk=self.instance.club_supervised_id)
            )


