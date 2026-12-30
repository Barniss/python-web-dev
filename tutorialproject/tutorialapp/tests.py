from datetime import timedelta
from io import StringIO

from django.contrib.auth.models import Permission, User
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from .models import (
    Announcement, BlogPost, Club, ClubLeadership, ClubMember, ClubsInCharge,
    Event, RegisteredStudent, StaffAdmin,
)

# Create your tests here.


def make_student(name, reg_no, **kwargs):
    return RegisteredStudent.objects.create(name=name, reg_no=reg_no, **kwargs)


def make_staff(username="staff", approved=True):
    user = User.objects.create_user(username, password="pass12345")
    return StaffAdmin.objects.create(user=user, name=username.title(), emp_id=username, approved=approved)


class AssignClubTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("root", password="pass12345"))
        self.staff = make_staff()
        self.approved = Club.objects.create(name="Approved Club", status="approved")
        self.others = [
            Club.objects.create(name=f"{status} club", status=status)
            for status in ("pending", "rejected", "suspended")
        ]

    def save_staff_page(self, rows):
        """Save the staff admin page with these (assignment, club) inline rows."""
        data = {
            "name": "Renamed", "emp_id": self.staff.emp_id, "user": self.staff.user_id, "approved": "on",
            "clubs_in_charge-TOTAL_FORMS": len(rows),
            "clubs_in_charge-INITIAL_FORMS": sum(1 for assignment, club in rows if assignment),
        }
        for i, (assignment, club) in enumerate(rows):
            data[f"clubs_in_charge-{i}-id"] = assignment.pk if assignment else ""
            data[f"clubs_in_charge-{i}-staff_supervisor"] = self.staff.pk
            data[f"clubs_in_charge-{i}-club_supervised"] = club.pk
        return self.client.post(reverse("admin:tutorialapp_staffadmin_change", args=[self.staff.pk]), data)

    def test_model_rejects_clubs_that_are_not_approved(self):
        ClubsInCharge(staff_supervisor=self.staff, club_supervised=self.approved).full_clean()
        for club in self.others:
            with self.subTest(club.status), self.assertRaises(ValidationError):
                ClubsInCharge(staff_supervisor=self.staff, club_supervised=club).full_clean()

    def test_admin_only_offers_approved_clubs(self):
        for url in (
            reverse("admin:tutorialapp_staffadmin_change", args=[self.staff.pk]),
            reverse("admin:tutorialapp_clubsincharge_add"),
        ):
            response = self.client.get(url)
            self.assertContains(response, "Approved Club")
            for club in self.others:
                self.assertNotContains(response, club.name)

    def test_admin_saves_approved_club_and_refuses_the_rest(self):
        self.assertEqual(self.save_staff_page([(None, self.approved)]).status_code, 302)
        for club in self.others:
            self.assertEqual(self.save_staff_page([(None, club)]).status_code, 200)
        self.assertEqual(
            list(ClubsInCharge.objects.values_list("club_supervised", flat=True)), [self.approved.pk]
        )

    def test_supervisor_can_be_edited_after_their_club_is_suspended(self):
        assignment = ClubsInCharge.objects.create(staff_supervisor=self.staff, club_supervised=self.approved)
        Club.objects.filter(pk=self.approved.pk).update(status="suspended")
        self.assertEqual(self.save_staff_page([(assignment, self.approved)]).status_code, 302)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.name, "Renamed")
        # Moving that row to another unapproved club is still refused
        self.assertEqual(self.save_staff_page([(assignment, self.others[0])]).status_code, 200)

    def test_view_only_admin_can_open_an_assignment(self):
        assignment = ClubsInCharge.objects.create(staff_supervisor=self.staff, club_supervised=self.approved)
        viewer = User.objects.create_user("viewer", password="pass12345", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(codename="view_clubsincharge"))
        self.client.force_login(viewer)
        response = self.client.get(reverse("admin:tutorialapp_clubsincharge_change", args=[assignment.pk]))
        self.assertEqual(response.status_code, 200)


class StaffDashboardTests(TestCase):
    def setUp(self):
        self.staff = make_staff()
        self.client.force_login(self.staff.user)

    def supervise(self, **kwargs):
        club = Club.objects.create(**{"name": "Chess Club", "status": "approved", **kwargs})
        ClubsInCharge.objects.create(staff_supervisor=self.staff, club_supervised=club)
        return club

    def test_total_members_is_gone(self):
        self.supervise()
        self.assertNotContains(self.client.get(reverse("staff_dashboard")), "Total member")

    def test_member_count_comes_from_approved_club_members(self):
        club = self.supervise()
        for n, status in enumerate(["approved", "approved", "approved", "pending", "rejected", "left"]):
            ClubMember.objects.create(student=make_student(f"P{n}", f"P{n}"), club=club, status=status)
        # A second supervisor must not double the count
        ClubsInCharge.objects.create(staff_supervisor=make_staff("other"), club_supervised=club)
        for page in ("staff_dashboard", "home"):
            with self.subTest(page):
                response = self.client.get(reverse(page))
                self.assertContains(response, "3 members")

    def test_shows_leader_and_link_to_club_page(self):
        club = self.supervise()
        ClubLeadership.objects.create(student=make_student("Alice", "S1"), club=club, approved=True)
        ClubLeadership.objects.create(student=make_student("Bob", "S2"), club=club, approved=False)
        ClubLeadership.objects.create(student=make_student("Cara", "S3"), club=club, role="deputy", approved=True)
        response = self.client.get(reverse("staff_dashboard"))
        self.assertContains(response, "Alice")
        self.assertNotContains(response, "Bob")
        self.assertNotContains(response, "Cara")
        self.assertContains(response, reverse("club_detail", args=[club.pk]))

    def test_leader_falls_back_to_the_fields_on_club(self):
        self.supervise(name="A", club_leader_student=make_student("Dan", "S4"))
        self.supervise(name="B", leader=User.objects.create_user("erin"))
        self.supervise(name="C")
        response = self.client.get(reverse("staff_dashboard"))
        for text in ("Dan", "erin", "Not assigned yet"):
            self.assertContains(response, text)

    def test_no_link_when_club_is_not_approved(self):
        club = self.supervise(status="suspended")
        self.assertNotContains(
            self.client.get(reverse("staff_dashboard")), reverse("club_detail", args=[club.pk])
        )

    def test_clubs_are_sorted_by_name(self):
        for name in ("Drama", "Chess", "Art"):
            self.supervise(name=name)
        for page, key in (("staff_dashboard", "clubs"), ("home", "featured_clubs")):
            with self.subTest(page):
                clubs = self.client.get(reverse(page)).context[key]
                self.assertEqual([club.name for club in clubs], ["Art", "Chess", "Drama"])

    def test_query_count_does_not_grow_with_clubs(self):
        def add_club(n):
            club = self.supervise(name=f"Club {n}", leader=User.objects.create_user(f"leader{n}"))
            ClubLeadership.objects.create(student=make_student(f"P{n}", f"P{n}"), club=club, approved=True)

        def count_queries():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(reverse("staff_dashboard"))
            return len(queries)

        add_club(1)
        queries_for_one_club = count_queries()
        add_club(2)
        add_club(3)
        self.assertEqual(count_queries(), queries_for_one_club)


class HomeStatisticsTests(TestCase):
    def stats(self):
        return self.client.get(reverse("home")).context["stats"]

    def test_members_are_approved_club_members_counted_once(self):
        chess, drama = (Club.objects.create(name=name) for name in ("Chess", "Drama"))
        both = make_student("In both clubs", "S1")
        ClubMember.objects.create(student=both, club=chess, status="approved")
        ClubMember.objects.create(student=both, club=drama, status="approved")
        ClubMember.objects.create(student=make_student("One club", "S2"), club=chess, status="approved")
        for status in ("pending", "rejected", "left"):
            ClubMember.objects.create(student=make_student(status, status), club=chess, status=status)
        make_student("In no club", "S3")
        self.assertEqual(self.stats()["total_members"], 2)

    def test_leaders_match_the_club_pages_and_are_counted_once(self):
        def lead(club, student, **kwargs):
            ClubLeadership.objects.create(club=club, student=student, **{"approved": True, **kwargs})

        chess, drama = (Club.objects.create(name=name) for name in ("Chess", "Drama"))
        head = make_student("Head", "S1")
        lead(chess, head)
        lead(drama, head)
        lead(chess, make_student("Secretary", "S2"), role="secretary")
        lead(chess, make_student("Not approved", "S3"), role="deputy", approved=False)
        self.assertEqual(self.stats()["active_leaders"], 2)

        # Clubs whose leader is only recorded on the club itself
        user = User.objects.create_user("erin")
        Club.objects.create(name="Art", leader=user)
        Club.objects.create(name="Music", leader=user)
        Club.objects.create(name="Film", club_leader_student=head)
        Club.objects.create(name="No leader")
        self.assertEqual(self.stats()["active_leaders"], 3)


class ClubPageTests(TestCase):
    def setUp(self):
        self.club = Club.objects.create(name="Chess Club", description="We play chess", status="approved")
        self.url = reverse("club_detail", args=[self.club.pk])
        self.leader = make_student("Leader Lea", "L1")
        ClubLeadership.objects.create(student=self.leader, club=self.club, approved=True)
        ClubMember.objects.create(student=self.leader, club=self.club, status="approved")
        for n in range(12):
            ClubMember.objects.create(
                student=make_student(f"Member {n}", f"M{n}"), club=self.club, status="approved"
            )
        ClubMember.objects.create(student=make_student("Pending Pat", "M99"), club=self.club)

        now = timezone.now()
        Event.objects.create(club=self.club, title="Future Match", date_time=now + timedelta(days=1), venue="Hall")
        Event.objects.create(club=self.club, title="Old Match", date_time=now - timedelta(days=1), venue="Hall")
        Announcement.objects.create(club=self.club, title="New boards", content="They arrived")
        BlogPost.objects.create(club=self.club, leader=self.leader, title="Opening tips", content="Play e4")

        other = Club.objects.create(name="Other Club", status="approved")
        Event.objects.create(club=other, title="Other Event", date_time=now + timedelta(days=1), venue="Hall")
        Announcement.objects.create(club=other, title="Other News", content="x")
        BlogPost.objects.create(club=other, leader=self.leader, title="Other Post", content="x")

    def login(self, username="someone", **student):
        user = User.objects.create_user(username)
        if student:
            make_student(username, username, user=user, **student)
        self.client.force_login(user)

    def assertPeopleHidden(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Only registered students and staff admins")
        self.assertNotContains(response, "Leader Lea")
        self.assertNotContains(response, "Member 1")
        self.assertNotIn("leaders", response.context)
        self.assertNotIn("members", response.context)

    def assertPeopleShown(self):
        response = self.client.get(self.url)
        self.assertEqual([p["name"] for p in response.context["leaders"]], ["Leader Lea"])
        names = [m.student.name for m in response.context["members"]]
        self.assertEqual(len(names), 10)
        self.assertNotIn("Leader Lea", names)
        self.assertNotIn("Pending Pat", names)
        self.assertContains(response, "Showing 10 of 12 members")

    def test_everyone_sees_this_clubs_events_announcements_and_posts(self):
        response = self.client.get(self.url)
        for text in ("Future Match", "New boards", "Opening tips"):
            self.assertContains(response, text)
        for text in ("Old Match", "Other Event", "Other News", "Other Post"):
            self.assertNotContains(response, text)

    def test_people_hidden_from_visitors(self):
        self.assertPeopleHidden()

    def test_people_hidden_from_accounts_without_a_role(self):
        self.login()
        self.assertPeopleHidden()

    def test_people_hidden_from_unapproved_staff(self):
        self.client.force_login(make_staff(approved=False).user)
        self.assertPeopleHidden()

    def test_people_shown_to_students(self):
        self.login(school_name="Science")
        self.assertPeopleShown()

    def test_people_shown_to_student_admins(self):
        self.login(is_student_admin=True)
        self.assertPeopleShown()

    def test_people_shown_to_approved_staff(self):
        self.client.force_login(make_staff().user)
        self.assertPeopleShown()

    def test_club_leader_comes_before_other_roles(self):
        ClubLeadership.objects.create(
            student=make_student("Deputy Dee", "D1"), club=self.club, role="deputy", approved=True
        )
        self.assertEqual([p["name"] for p in self.club.get_leaders()], ["Leader Lea", "Deputy Dee"])

    def test_page_opens_when_superuser_approves_the_club(self):
        club = Club.objects.create(name="New Club", description="Brand new")
        url = reverse("club_detail", args=[club.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.force_login(User.objects.create_superuser("root", password="pass12345"))
        response = self.client.post(reverse("admin:tutorialapp_club_change", args=[club.pk]), {
            "name": club.name, "description": club.description, "category": club.category,
            "status": "approved", "creation_date": "2026-01-01",
        })
        self.assertEqual(response.status_code, 302)
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get(reverse("club_list")), url)

        Club.objects.filter(pk=club.pk).update(status="suspended")
        self.assertEqual(self.client.get(url).status_code, 404)


class SeedDemoDataTests(TestCase):
    def seed(self, **options):
        call_command("seed_demo_data", stdout=StringIO(), **options)

    def test_adds_the_requested_amount_of_data(self):
        self.seed(password="pass12345")
        staff = StaffAdmin.objects.get()
        self.assertTrue(staff.approved)
        self.assertEqual(Club.objects.filter(status="approved", supervisors__staff_supervisor=staff).count(), 5)
        self.assertEqual(RegisteredStudent.objects.values("name").distinct().count(), 60)
        for club in Club.objects.all():
            with self.subTest(club.name):
                self.assertEqual(club.members.filter(status="approved").count(), 10)
                self.assertEqual([p["role"] for p in club.get_leaders()], ["leader", "secretary"])
                self.assertEqual(club.events.filter(date_time__gt=timezone.now()).count(), 5)
                self.assertEqual(club.announcements.count(), 5)
                self.assertEqual(club.blog_posts.count(), 5)
                for row in [club, *club.events.all(), *club.announcements.all(), *club.blog_posts.all()]:
                    row.full_clean()
        self.assertTrue(self.client.login(username="demo_staff", password="pass12345"))
        self.assertContains(self.client.get(reverse("staff_dashboard")), "10 members", count=5)

    def test_refuses_to_run_twice(self):
        self.seed()
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(Club.objects.count(), 5)

    def test_remove_keeps_everything_else(self):
        club = Club.objects.create(name="Real Club", status="approved")
        Announcement.objects.create(title="Real news", content="x", club=club)
        make_student("Real Student", "R1")
        real_staff = make_staff()
        self.seed()
        # Even a real club supervised by the sample staff admin must survive
        ClubsInCharge.objects.create(
            staff_supervisor=StaffAdmin.objects.get(emp_id="DEMO-STAFF"), club_supervised=club
        )
        self.seed(remove=True)
        self.assertEqual(Club.objects.get(), club)
        self.assertEqual(Announcement.objects.get().title, "Real news")
        self.assertEqual(RegisteredStudent.objects.get().name, "Real Student")
        self.assertEqual(StaffAdmin.objects.get(), real_staff)
        self.assertEqual(User.objects.get(), real_staff.user)
        self.assertFalse(Event.objects.exists() or BlogPost.objects.exists() or ClubMember.objects.exists())
        self.seed()  # and it can be added again
