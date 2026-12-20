from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Company, Profile
from applications.models import Application, SavedJob
from jobs.models import Job


class Command(BaseCommand):
    help = "Populate the database with sample employers, candidates, jobs, and applications."

    def handle(self, *args, **options):
        employers_data = [
            {
                "username": "northline_hr",
                "email": "hr@northline.example.com",
                "company": {
                    "name": "Northline Labs",
                    "location": "New York, NY",
                    "website": "https://northlinelabs.example.com",
                    "description": (
                        "Northline Labs builds practical web tools and internal analytics software "
                        "for small logistics and retail businesses."
                    ),
                },
            },
            {
                "username": "kestrel_studio",
                "email": "jobs@kestrelstudio.example.com",
                "company": {
                    "name": "Kestrel Design Studio",
                    "location": "Austin, TX",
                    "website": "https://kestrelstudio.example.com",
                    "description": (
                        "Independent digital product and brand studio working with early-stage "
                        "startups and educational institutions."
                    ),
                },
            },
            {
                "username": "pinecone_ops",
                "email": "team@pineconepay.example.com",
                "company": {
                    "name": "Pinecone Financial",
                    "location": "Chicago, IL",
                    "website": "https://pineconefinancial.example.com",
                    "description": (
                        "Bookkeeping, invoicing, and cash-flow software built for freelancers and "
                        "growing agencies."
                    ),
                },
            },
        ]

        companies = {}
        for item in employers_data:
            user, created = User.objects.get_or_create(
                username=item["username"],
                defaults={"email": item["email"]},
            )
            if created:
                user.set_password("demo1234")
                user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.role = Profile.ROLE_EMPLOYER
            profile.save()

            company, _ = Company.objects.get_or_create(
                employer=user,
                defaults=item["company"],
            )
            companies[item["company"]["name"]] = company

        candidate, created = User.objects.get_or_create(
            username="alex_student",
            defaults={
                "email": "alex@student.example.com",
                "first_name": "Alex",
                "last_name": "Rivera",
            },
        )
        if created:
            candidate.set_password("demo1234")
            candidate.save()
        c_profile, _ = Profile.objects.get_or_create(user=candidate)
        c_profile.role = Profile.ROLE_CANDIDATE
        c_profile.location = "New York, NY"
        c_profile.phone = "+1 555 204 8891"
        c_profile.bio = (
            "Computer Science undergraduate interested in backend web development, "
            "databases, and clean user interfaces."
        )
        c_profile.skills = "Python, Django, SQLite, HTML, CSS, JavaScript, Git"
        c_profile.education = "B.S. in Computer Science, State University (Expected 2027)"
        c_profile.experience = (
            "Web Development Assistant at University IT Center (2025 - Present): "
            "maintained internal Django portals and student registration tools."
        )
        c_profile.save()

        sample_jobs = [
            {
                "company": companies["Northline Labs"],
                "title": "Junior Python / Django Developer",
                "category": "software",
                "location": "New York, NY",
                "salary_min": 3200,
                "salary_max": 4500,
                "employment_type": "full_time",
                "experience_level": "junior",
                "required_skills": "Python, Django, SQL, HTML, CSS, Git",
                "description": (
                    "We are looking for a Junior Python Developer to help maintain and extend our "
                    "Django-based customer portal.\n\n"
                    "Responsibilities:\n"
                    "- Build new features using Django views, templates, and ORM\n"
                    "- Write clean SQL queries and fix bugs reported by support\n"
                    "- Collaborate with designers to keep forms and tables easy to use\n\n"
                    "Requirements:\n"
                    "- Solid understanding of Python and Django fundamentals\n"
                    "- Basic familiarity with HTML, CSS, and relational databases"
                ),
            },
            {
                "company": companies["Kestrel Design Studio"],
                "title": "UI/UX Design Intern",
                "category": "design",
                "location": "Austin, TX",
                "salary_min": 1400,
                "salary_max": 1900,
                "employment_type": "internship",
                "experience_level": "intern",
                "required_skills": "Figma, Wireframing, Typography, Prototyping",
                "description": (
                    "Join our small design team for a paid 4-month internship working on real "
                    "client websites and mobile interfaces.\n\n"
                    "What you will do:\n"
                    "- Assist senior designers with wireframes and layout studies\n"
                    "- Prepare component libraries and design handoff notes\n"
                    "- Participate in weekly design critiques"
                ),
            },
            {
                "company": companies["Pinecone Financial"],
                "title": "Junior Data Analyst",
                "category": "data",
                "location": "Remote",
                "salary_min": 3000,
                "salary_max": 4200,
                "employment_type": "remote",
                "experience_level": "junior",
                "required_skills": "SQL, Python, Excel, Data Visualization",
                "description": (
                    "Help our product and finance teams turn billing and usage records into clear "
                    "weekly reports.\n\n"
                    "Responsibilities:\n"
                    "- Maintain SQL queries and monthly KPI spreadsheets\n"
                    "- Spot trends in customer retention and onboarding drop-off\n"
                    "- Present findings clearly to non-technical teammates"
                ),
            },
            {
                "company": companies["Northline Labs"],
                "title": "Frontend Developer (HTML/CSS/JS)",
                "category": "software",
                "location": "Remote",
                "salary_min": 3800,
                "salary_max": 5200,
                "employment_type": "remote",
                "experience_level": "middle",
                "required_skills": "HTML5, CSS3, JavaScript, Accessibility, Git",
                "description": (
                    "We value fast, semantic web pages without unnecessary framework overhead. "
                    "You will own the HTML templates, CSS architecture, and progressive JavaScript "
                    "enhancements across our web applications."
                ),
            },
            {
                "company": companies["Kestrel Design Studio"],
                "title": "Content & Digital Marketing Specialist",
                "category": "marketing",
                "location": "Austin, TX",
                "salary_min": 2400,
                "salary_max": 3300,
                "employment_type": "part_time",
                "experience_level": "junior",
                "required_skills": "Copywriting, SEO, Google Analytics, Social Media",
                "description": (
                    "Part-time role (20-25 hours/week) managing case studies, studio blog posts, "
                    "and basic search performance tracking."
                ),
            },
            {
                "company": companies["Pinecone Financial"],
                "title": "Customer Support Associate",
                "category": "support",
                "location": "Chicago, IL",
                "salary_min": 2200,
                "salary_max": 2900,
                "employment_type": "full_time",
                "experience_level": "intern",
                "required_skills": "Communication, Troubleshooting, Documentation",
                "description": (
                    "Answer customer questions via email and chat, document recurring issues for "
                    "the engineering team, and keep our help center articles accurate."
                ),
            },
            {
                "company": companies["Pinecone Financial"],
                "title": "Product Manager",
                "category": "product",
                "location": "Chicago, IL",
                "salary_min": 5500,
                "salary_max": 7200,
                "employment_type": "full_time",
                "experience_level": "senior",
                "required_skills": "Roadmapping, User Research, SQL, Agile",
                "description": (
                    "Lead our invoicing product area from customer interviews through release. "
                    "You will work closely with 4 engineers and 1 product designer."
                ),
            },
        ]

        created_jobs = []
        for job_data in sample_jobs:
            job, _ = Job.objects.get_or_create(
                company=job_data["company"],
                title=job_data["title"],
                defaults=job_data,
            )
            created_jobs.append(job)

        if created_jobs:
            Application.objects.get_or_create(
                candidate=candidate,
                job=created_jobs[0],
                defaults={
                    "cover_letter": (
                        "Hello Northline Labs team, I have been building web apps with Django "
                        "and SQLite during my coursework and would love to join as a junior developer."
                    ),
                    "status": Application.STATUS_PENDING,
                },
            )
            SavedJob.objects.get_or_create(candidate=candidate, job=created_jobs[2])

        self.stdout.write(self.style.SUCCESS("Sample data created successfully."))
        self.stdout.write("Demo Candidate -> username: alex_student | password: demo1234")
        self.stdout.write("Demo Employer  -> username: northline_hr | password: demo1234")
