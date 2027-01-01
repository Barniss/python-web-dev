from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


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
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class RegisteredStudent(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student",
        null=False,
        blank=False,
        help_text="Every registered student must have a User account.",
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

    def clean(self):
        if self.user_id and not self.email:
            self.email = self.user.email

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class StaffAdmin(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="staff_profile",
        null=False,
        blank=False,
        help_text="Every staff admin must have a User account.",
    )
    emp_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    school_name = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.emp_id})"

    def clean(self):
        if self.user_id and hasattr(self.user, "student"):
            raise ValidationError(
                "A StaffAdmin cannot also be a RegisteredStudent."
            )
        if self.user_id and not self.email:
            self.email = self.user.email

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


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
    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="academic"
    )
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
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending"
    )
    creation_date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
    def clean(self):
      if not self.leader and not self.club_leader_student:
        raise ValidationError("A club must have a leader.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class ClubLeadership(models.Model):
    ROLE_CHOICES = [
        ("leader", "Club Leader"),
        ("deputy", "Deputy Leader"),
        ("secretary", "Secretary"),
        ("treasurer", "Treasurer"),
    ]

    student = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.PROTECT,
        related_name="leadership_roles",
        help_text="Only registered students (with a linked User) can be club leaders.",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="leaderships",
    )
    role = models.CharField(
        max_length=30, choices=ROLE_CHOICES, default="leader"
    )
    approved = models.BooleanField(default=False)
    appointed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "club")
        ordering = ["club", "role"]

    def clean(self):
        if self.student_id:
            if not self.student.user_id:
                raise ValidationError({
                    "student": "This student is not linked to a User account."
                })
            
            # New rule: must be an approved member of the club
            if self.club_id:
                is_member = ClubMember.objects.filter(
                    student=self.student,
                    club=self.club,
                    status="approved"
                ).exists()
                
                if not is_member:
                    raise ValidationError({
                        "student": "This student must be an approved member of the club before becoming a club leader."
                    })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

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
        on_delete=models.PROTECT,
        related_name="memberships",
        help_text="Only registered students (with a linked User) can be club members.",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="members",
    )
    status = models.CharField(
        max_length=20, choices=MEMBER_STATUS, default="pending"
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "club")
        ordering = ["-joined_at"]

    def clean(self):
        if self.student_id and not self.student.user_id:
            raise ValidationError({
                "student": "This student is not linked to a User account."
            })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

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

class Notification(models.Model):
    student = models.ForeignKey(
        RegisteredStudent,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification for {self.student.name}: {self.message[:30]}"