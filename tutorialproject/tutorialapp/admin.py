from django.contrib import admin
from .models import (
    Profile,
    Post,
    RegisteredStudent,
    StaffAdmin,
    Club,
    ClubLeadership,
    ClubMember,
    Announcement,
    Event,
    BlogPost,
)

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(RegisteredStudent)
admin.site.register(StaffAdmin)
admin.site.register(Club)
admin.site.register(ClubLeadership)
admin.site.register(ClubMember)
admin.site.register(Announcement)
admin.site.register(Event)
admin.site.register(BlogPost)