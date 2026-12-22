
from django.contrib.auth.models import User
from django.db import models


# Create your models here.

class Profile(models.Model):
       user = models.OneToOneField(
              User,
              on_delete=models.CASCADE,
              related_name="profile",
       )
       bio = models.TextField(max_length=500, blank=True)
       location = models.CharField(max_length=30, blank=True)
       birth_date = models.DateField(null=True, blank=True)

       def __str__(self):
            return f"Profile of {self.user.username}"


class Post(models.Model):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return self.title


class Club(models.Model):
    CATEGORY_CHOICES = [
        ("tech", "Technology"),
        ("sports", "Sports"),
        ("arts", "Arts & Culture"),
        ("academic", "Academic"),
        ("volunteer", "Volunteering"),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(max_length=500)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="academic")
    leader = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="led_clubs",
    )
    email = models.EmailField(blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name