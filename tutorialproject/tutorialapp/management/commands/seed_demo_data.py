"""Fill the database with sample clubs so every page has something to show.

    python manage.py seed_demo_data                    add the sample data
    python manage.py seed_demo_data --password secret  choose the staff password
    python manage.py seed_demo_data --remove           delete the sample data
"""
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import get_random_string

from tutorialapp.models import (
    Announcement, BlogPost, Club, ClubLeadership, ClubMember, ClubsInCharge,
    Event, RegisteredStudent, StaffAdmin,
)

# These mark the sample rows, so --remove never touches real data
STAFF_USERNAME = "demo_staff"
STAFF_EMP_ID = "DEMO-STAFF"
REG_NO_PREFIX = "DEMO-"
EMAIL_DOMAIN = "@demo.example.com"

MEMBERS_PER_CLUB = 10

FIRST_NAMES = [
    "Alice", "Brian", "Chantal", "David", "Esther", "Frank", "Grace", "Henry", "Irene", "James",
    "Keza", "Liam", "Marie", "Nathan", "Olive", "Patrick", "Queen", "Robert", "Sandra", "Thierry",
]
LAST_NAMES = ["Uwase", "Mugisha", "Okoro", "Mensah", "Kamau", "Ishimwe", "Banda", "Tan", "Silva", "Keita"]

CLUBS = [
    {
        "name": "Robotics Club",
        "slug": "robotics",
        "category": "tech",
        "description": "We design, build and program robots, from simple line followers to competition machines.",
        "announcements": [
            ("New robot kits have arrived", "Twelve new starter kits are ready. Collect yours from Lab 3."),
            ("Weekly meeting moved to Thursday", "From this week we meet every Thursday at 4 pm in Lab 3."),
            ("Competition team announced", "Congratulations to the six students chosen for the national contest."),
            ("Please return borrowed tools", "Several soldering irons are missing. Please bring them back by Friday."),
            ("Beginners are welcome", "You do not need any experience. We pair every new member with a mentor."),
        ],
        "events": [
            ("Line Follower Contest", "Lab 3", "Build a robot that follows a track. The fastest lap wins."),
            ("Arduino for Beginners", "Computer Lab 1", "A hands-on introduction to sensors and motors."),
            ("Drone Flying Demo", "Main Field", "Watch our drones fly and try the controls yourself."),
            ("Robot Repair Day", "Lab 3", "Bring a broken robot and leave with a working one."),
            ("Robotics Open Day", "Innovation Hub", "See this year's projects and meet the people behind them."),
        ],
        "posts": [
            ("How we built our first robot arm", "It took three weeks, two burnt motors and a lot of tape."),
            ("Choosing your first microcontroller", "Start with something simple and well documented."),
            ("What we learned from losing", "Our robot stopped halfway. We now test the battery first."),
            ("Five sensors every beginner should try", "Distance, light, touch, sound and temperature."),
            ("Why teamwork beats clever code", "The best robots come from teams that talk to each other."),
        ],
    },
    {
        "name": "Football Club",
        "slug": "football",
        "category": "sports",
        "description": "Training, friendly matches and inter-university tournaments for players of every level.",
        "announcements": [
            ("Training times updated", "Training is now on Tuesdays and Fridays at 5 pm on the Main Field."),
            ("New kits are here", "Pick up your new shirt from the sports office with your student card."),
            ("Trials for the first team", "Trials are open to all members. Bring boots and water."),
            ("We won the friendly", "Great work by everyone in Saturday's 3-1 win."),
            ("Volunteers needed", "We need four people to help run the inter-faculty tournament."),
        ],
        "events": [
            ("First Team Trials", "Main Field", "Show the coaches what you can do."),
            ("Inter-Faculty Tournament", "Main Field", "Eight faculties, one trophy."),
            ("Fitness Bootcamp", "University Gym", "An hour of strength and speed work with our coach."),
            ("Referee Workshop", "Room B12", "Learn the laws of the game and how to apply them."),
            ("End of Season Match", "City Stadium", "Current players take on former students."),
        ],
        "posts": [
            ("Our season so far", "Six wins, two draws and one match we would rather forget."),
            ("Warming up properly", "Ten minutes of warming up can save you six weeks of injury."),
            ("Meet our goalkeeper", "She started as a striker and never looked back."),
            ("Eating well on match day", "Keep it simple: rice, fruit and plenty of water."),
            ("Balancing football and exams", "Plan your week early and tell your coach about deadlines."),
        ],
    },
    {
        "name": "Entrepreneurship Club",
        "slug": "entrepreneurship",
        "category": "business",
        "description": "We help students turn ideas into small businesses through mentoring, pitches and workshops.",
        "announcements": [
            ("Pitch competition is open", "Send us your idea in one page before the end of the month."),
            ("New mentors have joined", "Three local business owners are now mentoring our members."),
            ("Startup fund results", "Two student teams will receive seed funding this term."),
            ("Market day stalls available", "Members can book a free stall to sell their products."),
            ("Join a founding team", "Four teams are looking for designers and developers."),
        ],
        "events": [
            ("Student Pitch Night", "Main Auditorium", "Five minutes to convince the judges."),
            ("Business Plan Workshop", "Room A5", "Write a clear plan in one afternoon."),
            ("Campus Market Day", "Central Courtyard", "Buy and sell products made by students."),
            ("Meet the Founders", "Innovation Hub", "Three founders share what went wrong and what worked."),
            ("Budgeting Basics", "Room A5", "Learn to price a product and track your costs."),
        ],
        "posts": [
            ("From dorm room to first sale", "Our first customer was a neighbour. That is a good start."),
            ("Three mistakes in my first pitch", "I talked too fast, too long and only about myself."),
            ("Finding a business partner", "Work on something small together before you commit."),
            ("Pricing your product", "If nobody ever says it is expensive, it may be too cheap."),
            ("Why we closed our first business", "Closing it taught us more than running it did."),
        ],
    },
    {
        "name": "Drama Club",
        "slug": "drama",
        "category": "arts",
        "description": "Acting, writing and stage production, with two full shows every academic year.",
        "announcements": [
            ("Auditions open for the new play", "Sign up at the theatre door. No monologue is needed."),
            ("Rehearsal schedule posted", "Check the theatre notice board for your group's times."),
            ("We need costume helpers", "If you can sew, or want to learn, come and join us."),
            ("Thank you for a full house", "All three nights sold out. Thank you for your support."),
            ("Script submissions welcome", "Send in your short plays. The best three will be staged."),
        ],
        "events": [
            ("Auditions", "University Theatre", "Read a short scene with members of the cast."),
            ("Improvisation Night", "Student Centre", "No scripts and no plans, just quick thinking."),
            ("Stage Lighting Workshop", "University Theatre", "Learn how light changes the mood of a scene."),
            ("Short Play Festival", "University Theatre", "Three new plays written by students."),
            ("Opening Night", "Main Auditorium", "The first performance of this term's production."),
        ],
        "posts": [
            ("Beating stage fright", "Breathe out slowly, find one friendly face and begin."),
            ("A week backstage", "Nobody claps for the stage crew, but nothing works without them."),
            ("Learning lines quickly", "Say them while walking. Movement helps you remember."),
            ("Writing a ten minute play", "Two people, one room and one problem are enough."),
            ("Why we love rehearsals", "The best mistakes happen before the audience arrives."),
        ],
    },
    {
        "name": "Green Campus Club",
        "slug": "green",
        "category": "environment",
        "description": "Tree planting, recycling and practical projects that make our campus greener.",
        "announcements": [
            ("Two hundred trees planted", "Thank you to everyone who joined us on planting day."),
            ("New recycling bins on campus", "Look for the blue bins outside every lecture block."),
            ("Garden volunteers wanted", "Help us water the campus garden one morning a week."),
            ("Bottle collection results", "We collected over 900 plastic bottles last month."),
            ("Bring your own cup", "The cafeteria now gives a discount if you bring a cup."),
        ],
        "events": [
            ("Tree Planting Day", "North Gate", "We bring the seedlings. You bring the energy."),
            ("Campus Clean-Up", "Central Courtyard", "Gloves and bags are provided."),
            ("Composting Workshop", "Campus Garden", "Turn kitchen waste into healthy soil."),
            ("Climate Film Evening", "Room C1", "A short documentary followed by a discussion."),
            ("Bike to Campus Day", "Main Gate", "Leave the car at home and ride with us."),
        ],
        "posts": [
            ("How to start a small garden", "Begin with herbs. They grow quickly and forgive mistakes."),
            ("Our plastic-free week", "It was harder than we expected, and worth it."),
            ("Where campus waste goes", "We followed one bin for a day to find out."),
            ("Five easy ways to save water", "Start by reporting the taps that drip."),
            ("What two hundred trees will do", "Shade, cleaner air and a home for birds."),
        ],
    },
]


def make_students(club_index, count):
    """Unsaved students for one club. Names and numbers never repeat between clubs."""
    first = club_index * count
    return [
        RegisteredStudent(
            name=f"{FIRST_NAMES[n % 20]} {LAST_NAMES[(n + n // 20) % 10]}",
            reg_no=f"{REG_NO_PREFIX}{n + 1:03}",
            email=f"student{n + 1:03}{EMAIL_DOMAIN}",
            school_name="Demo School",
        )
        for n in range(first, first + count)
    ]


class Command(BaseCommand):
    help = "Adds 5 sample clubs with leaders, members, events, announcements, blog posts and one staff admin."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Password for the staff admin. A random one is made if left out.")
        parser.add_argument("--remove", action="store_true", help="Delete the sample data instead of adding it.")

    @transaction.atomic  # add or remove everything, or nothing
    def handle(self, *args, **options):
        if options["remove"]:
            self.remove()
        else:
            self.add(options["password"] or get_random_string(12))

    def add(self, password):
        if (
            User.objects.filter(username=STAFF_USERNAME).exists()
            or StaffAdmin.objects.filter(emp_id=STAFF_EMP_ID).exists()
            or RegisteredStudent.objects.filter(reg_no__startswith=REG_NO_PREFIX).exists()
            or Club.objects.filter(email__endswith=EMAIL_DOMAIN).exists()
        ):
            raise CommandError("The sample data is already there. Run with --remove first to start again.")

        now = timezone.now()
        user = User.objects.create_user(STAFF_USERNAME, f"staff{EMAIL_DOMAIN}", password)
        staff = StaffAdmin.objects.create(
            user=user, name="Diane Mukamana", emp_id=STAFF_EMP_ID, email=user.email,
            school_name="Demo School", approved=True,
        )

        for club_index, data in enumerate(CLUBS):
            head, secretary, *members = RegisteredStudent.objects.bulk_create(
                make_students(club_index, MEMBERS_PER_CLUB + 2)
            )
            club = Club.objects.create(
                name=data["name"], description=data["description"], category=data["category"],
                email=data["slug"] + EMAIL_DOMAIN, club_leader_student=head, status="approved",
            )
            ClubsInCharge.objects.create(staff_supervisor=staff, club_supervised=club)
            ClubLeadership.objects.bulk_create([
                ClubLeadership(club=club, student=head, role="leader", approved=True),
                ClubLeadership(club=club, student=secretary, role="secretary", approved=True),
            ])
            ClubMember.objects.bulk_create(
                ClubMember(club=club, student=student, status="approved") for student in members
            )
            # One event a week, on a different day for each club, so all are upcoming
            Event.objects.bulk_create(
                Event(
                    club=club, title=title, venue=venue, description=description,
                    date_time=(now + timedelta(days=3 + 7 * n + club_index)).replace(
                        hour=14 + n % 4, minute=0, second=0, microsecond=0
                    ),
                    registration_required=n % 2 == 0,
                )
                for n, (title, venue, description) in enumerate(data["events"])
            )
            BlogPost.objects.bulk_create(
                BlogPost(
                    club=club, title=title, content=content,
                    leader=head if n % 2 == 0 else secretary,
                    date=now - timedelta(days=4 * n + club_index),
                )
                for n, (title, content) in enumerate(data["posts"])
            )
            announcements = Announcement.objects.bulk_create(
                Announcement(club=club, title=title, content=content)
                for title, content in data["announcements"]
            )
            # published_at is always set to "now" on creation, so spread the dates afterwards
            for n, announcement in enumerate(announcements):
                announcement.published_at = now - timedelta(days=3 * n + club_index)
            Announcement.objects.bulk_update(announcements, ["published_at"])

        self.stdout.write(self.style.SUCCESS(f"Added {len(CLUBS)} clubs with members, events and posts."))
        self.stdout.write(f"Staff admin login: {STAFF_USERNAME} / {password}")

    def remove(self):
        clubs = Club.objects.filter(email__endswith=EMAIL_DOMAIN)
        # Announcements outlive their club, so they have to be deleted first
        Announcement.objects.filter(club__in=clubs).delete()
        clubs.delete()
        RegisteredStudent.objects.filter(reg_no__startswith=REG_NO_PREFIX).delete()
        User.objects.filter(staff_profile__emp_id=STAFF_EMP_ID).delete()
        StaffAdmin.objects.filter(emp_id=STAFF_EMP_ID).delete()
        self.stdout.write(self.style.SUCCESS("Sample data removed."))