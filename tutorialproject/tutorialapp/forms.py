from django import forms
from .models import Profile, Post
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post, RegisteredStudent, StaffAdmin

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


class StaffSignUpForm(UserCreationForm):
    name = forms.CharField(max_length=150, label="Full Name")
    email = forms.EmailField(required=True)
    emp_id = forms.CharField(max_length=30, label="Employee ID")
    school_name = forms.CharField(max_length=150, required=False, label="Department / School")

    class Meta:
        model = User
        fields = ["username", "email", "name", "emp_id", "school_name", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_emp_id(self):
        emp_id = self.cleaned_data.get("emp_id")
        if StaffAdmin.objects.filter(emp_id__iexact=emp_id).exists():
            raise forms.ValidationError("This Employee ID is already registered.")
        return emp_id

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.is_staff = True
        if commit:
            user.save()
            StaffAdmin.objects.create(
                user=user,
                emp_id=self.cleaned_data["emp_id"],
                name=self.cleaned_data["name"],
                email=self.cleaned_data["email"],
                school_name=self.cleaned_data["school_name"],
            )
        return user

# tutorialapp/forms.py

