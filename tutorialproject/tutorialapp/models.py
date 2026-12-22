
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
        ("tech", "Technology & Innovation"),
        ("sports", "Sports & Recreation"),
        ("business", "Business & Entrepreneurship"),
        ("arts", "Arts & Culture"),
        ("environment", "Environment"),
        ("religion", "Religion & Spirituality"),
        ("academic", "Academic & Professional"),
        ("social", "Social & Community Service"),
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
    logo = models.ImageField(upload_to="club_logos/", blank=True, null=True)
    member_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Announcement(models.Model):
    title = models.CharField(max_length=150)
    content = models.TextField(max_length=500)
    club = models.ForeignKey(
        Club,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="announcements",
    )
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

class Event(models.Model):
     club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="events",
    )
     title = models.CharField(max_length=150)
     description = models.TextField(max_length=500)
     date_time = models.DateTimeField()
     venue = models.CharField(max_length=150)
     registration_required = models.BooleanField(default=False)
     created_at = models.DateTimeField(auto_now_add=True)

     class Meta:
        ordering = ["date_time"]

     def __str__(self):
        return f"{self.title} ({self.club.name})"

