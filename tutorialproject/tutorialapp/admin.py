from django.contrib import admin
from .forms import ClubsInChargeForm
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
    ClubsInCharge
)

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(RegisteredStudent)
# admin.site.register(StaffAdmin)
admin.site.register(Club)
admin.site.register(ClubLeadership)
admin.site.register(ClubMember)
admin.site.register(Announcement)
admin.site.register(Event)
admin.site.register(BlogPost)

class ClubsInChargeInline(admin.TabularInline):
    model = ClubsInCharge
    form = ClubsInChargeForm
    extra = 1


@admin.register(StaffAdmin)
class StaffAdminAdmin(admin.ModelAdmin):
    list_display = ("name", "emp_id", "email", "school_name", "approved", "created_at")
    list_filter = ("approved",)
    search_fields = ("name", "emp_id", "email")
    actions = ["approve_staff", "revoke_staff"]
    inlines = [ClubsInChargeInline]

    @admin.action(description="Approve selected staff admins", permissions=["change"])
    def approve_staff(self, request, queryset):
        count = queryset.update(approved=True)
        self.message_user(request, f"{count} staff admin(s) approved.")

    @admin.action(description="Revoke approval of selected staff admins", permissions=["change"])
    def revoke_staff(self, request, queryset):
        count = queryset.update(approved=False)
        self.message_user(request, f"{count} staff admin(s) revoked.")


@admin.register(ClubsInCharge)
class ClubsInChargeAdmin(admin.ModelAdmin):
    form = ClubsInChargeForm
    list_display = ("staff_supervisor", "club_supervised")
    list_filter = ("staff_supervisor",)
    list_select_related = ("staff_supervisor", "club_supervised")