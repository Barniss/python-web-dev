

from django.contrib import admin
from .models import Announcement, Club, Profile, Post, Event

# Register your models here.

admin.site.register(Profile)

admin.site.register(Post)
admin.site.register(Club)
admin.site.register(Event)
admin.site.register(Announcement)