import os
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


def validate_cv_file(value):
    ext = os.path.splitext(value.name)[1].lower()
    allowed_extensions = [".pdf", ".doc", ".docx"]
    if ext not in allowed_extensions:
        raise ValidationError("Only PDF, DOC, and DOCX files are allowed for CV uploads.")
    max_size_mb = 5
    if value.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f"CV file size cannot exceed {max_size_mb} MB.")


class Profile(models.Model):
    ROLE_CANDIDATE = "candidate"
    ROLE_EMPLOYER = "employer"

    ROLE_CHOICES = [
        (ROLE_CANDIDATE, "Candidate"),
        (ROLE_EMPLOYER, "Employer"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CANDIDATE)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    skills = models.TextField(
        blank=True,
        help_text="Enter skills separated by commas (e.g. Python, Django, SQL, HTML)",
    )
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    cv = models.FileField(
        upload_to="cvs/",
        blank=True,
        null=True,
        validators=[validate_cv_file],
    )

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_candidate(self):
        return self.role == self.ROLE_CANDIDATE

    @property
    def is_employer(self):
        return self.role == self.ROLE_EMPLOYER

    def skills_list(self):
        if not self.skills:
            return []
        return [skill.strip() for skill in self.skills.split(",") if skill.strip()]

    def cv_filename(self):
        if not self.cv:
            return ""
        return os.path.basename(self.cv.name)


class Company(models.Model):
    employer = models.OneToOneField(User, on_delete=models.CASCADE, related_name="company")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="company_logos/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name

    def initials(self):
        parts = self.name.split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return self.name[:2].upper() if self.name else "CO"
