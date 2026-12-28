
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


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

class RegisteredStudent(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student",
        null=True,
        blank=True,
    )
    reg_no = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    school_name = models.CharField(max_length=150, blank=True)
    is_student_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.reg_no})"


class StaffAdmin(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="staff_profile",
        null=True,
        blank=True,
    )
    emp_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    school_name = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False)   
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.emp_id})"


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

    STATUS_CHOICES = [
        ("pending", "Pending Approval"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("suspended", "Suspended"),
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
    club_leader_student = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="led_clubs_student",
    )
    email = models.EmailField(blank=True)
    contact_info = models.CharField(max_length=200, blank=True)
    logo = models.ImageField(upload_to="club_logos/", blank=True, null=True)
    member_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    creation_date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class ClubsInCharge(models.Model):
    # One row = one supervisor + one club.
    # A supervisor with three clubs has three rows.
    staff_supervisor = models.ForeignKey(
        StaffAdmin,
        on_delete=models.CASCADE,
        related_name="clubs_in_charge",
    )
    club_supervised = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="supervisors",
    )

    class Meta:
        ordering = ["staff_supervisor", "club_supervised"]
        unique_together = ("staff_supervisor", "club_supervised")
        verbose_name = "club in charge"
        verbose_name_plural = "clubs in charge"

    def __str__(self):
        clubs = Club.objects.filter(
            supervisors__staff_supervisor=self.staff_supervisor
        )
        club_names = ", ".join(club.name for club in clubs)
        return f"{self.staff_supervisor}: {club_names}"

class ClubLeadership(models.Model):
    ROLE_CHOICES = [
        ("leader", "Club Leader"),
        ("deputy", "Deputy Leader"),
        ("secretary", "Secretary"),
        ("treasurer", "Treasurer"),
    ]

    student = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.CASCADE,
        related_name="leadership_roles",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="leaderships",
    )
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="leader")
    approved = models.BooleanField(default=False)
    appointed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "club")
        ordering = ["club", "role"]

    def __str__(self):
        return f"{self.student.name} - {self.role} of {self.club.name}"


class ClubMember(models.Model):
    MEMBER_STATUS = [
        ("pending", "Pending Approval"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("left", "Left Club"),
    ]

    student = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="members",
    )
    status = models.CharField(max_length=20, choices=MEMBER_STATUS, default="pending")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "club")
        ordering = ["-joined_at"]

    def __str__(self):
        return f"{self.student.name} in {self.club.name} [{self.status}]"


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


class BlogPost(models.Model):
    leader = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.CASCADE,
        related_name="blog_posts",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=200)
    content = models.TextField(max_length=1000)
    date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return self.title