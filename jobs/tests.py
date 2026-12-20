from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Company, Profile
from applications.models import Application, SavedJob
from jobs.models import Job


class JobNestFlowTests(TestCase):
    def setUp(self):
        self.employer = User.objects.create_user(
            username="emp1", email="emp1@example.com", password="password123"
        )
        self.employer.profile.role = Profile.ROLE_EMPLOYER
        self.employer.profile.save()
        self.company = Company.objects.create(
            employer=self.employer,
            name="Acme Corp",
            location="Boston, MA",
            description="Test company",
        )

        self.candidate = User.objects.create_user(
            username="cand1", email="cand1@example.com", password="password123"
        )
        self.candidate.profile.role = Profile.ROLE_CANDIDATE
        self.candidate.profile.save()

        self.job = Job.objects.create(
            company=self.company,
            title="Python Developer",
            description="Build Django web apps.",
            category="software",
            location="Boston, MA",
            salary_min=3000,
            salary_max=5000,
            employment_type="full_time",
            experience_level="junior",
            required_skills="Python, Django",
        )

    def test_home_search_and_filter(self):
        response = self.client.get(reverse("jobs:home"), {"q": "Python", "category": "software"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Developer")

        response_empty = self.client.get(reverse("jobs:home"), {"category": "finance"})
        self.assertNotContains(response_empty, "Python Developer")

    def test_candidate_cannot_access_employer_dashboard(self):
        self.client.login(username="cand1", password="password123")
        response = self.client.get(reverse("applications:employer_dashboard"))
        self.assertRedirects(response, reverse("jobs:home"))

    def test_employer_cannot_apply_to_job(self):
        self.client.login(username="emp1", password="password123")
        response = self.client.post(
            reverse("applications:apply_job", args=[self.job.pk]),
            {"cover_letter": "Test"},
        )
        self.assertRedirects(response, reverse("applications:employer_dashboard"))
        self.assertEqual(Application.objects.count(), 0)

    def test_candidate_apply_and_prevent_duplicate(self):
        self.client.login(username="cand1", password="password123")
        self.client.post(
            reverse("applications:apply_job", args=[self.job.pk]),
            {"cover_letter": "Excited to apply."},
        )
        self.assertEqual(Application.objects.count(), 1)
        # Second attempt should not duplicate
        self.client.post(
            reverse("applications:apply_job", args=[self.job.pk]),
            {"cover_letter": "Second attempt."},
        )
        self.assertEqual(Application.objects.count(), 1)

    def test_employer_updates_application_status(self):
        app = Application.objects.create(candidate=self.candidate, job=self.job)
        self.client.login(username="emp1", password="password123")
        self.client.post(
            reverse("applications:update_status", args=[app.pk]),
            {"status": Application.STATUS_ACCEPTED},
        )
        app.refresh_from_db()
        self.assertEqual(app.status, Application.STATUS_ACCEPTED)

    def test_save_and_unsave_job(self):
        self.client.login(username="cand1", password="password123")
        self.client.post(reverse("applications:toggle_save_job", args=[self.job.pk]))
        self.assertTrue(SavedJob.objects.filter(candidate=self.candidate, job=self.job).exists())
        self.client.post(reverse("applications:toggle_save_job", args=[self.job.pk]))
        self.assertFalse(SavedJob.objects.filter(candidate=self.candidate, job=self.job).exists())
