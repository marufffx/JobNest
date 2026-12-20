from django.db import models
from accounts.models import Company


class Job(models.Model):
    CATEGORY_CHOICES = [
        ("software", "Software Development"),
        ("design", "Design"),
        ("marketing", "Marketing"),
        ("data", "Data & Analytics"),
        ("product", "Product Management"),
        ("finance", "Finance"),
        ("operations", "Operations"),
        ("support", "Customer Support"),
        ("other", "Other"),
    ]

    EMPLOYMENT_TYPE_CHOICES = [
        ("full_time", "Full-time"),
        ("part_time", "Part-time"),
        ("remote", "Remote"),
        ("internship", "Internship"),
    ]

    EXPERIENCE_LEVEL_CHOICES = [
        ("intern", "No experience / Intern"),
        ("junior", "Junior (1-2 years)"),
        ("middle", "Middle (2-4 years)"),
        ("senior", "Senior (4+ years)"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="jobs")
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="software")
    location = models.CharField(max_length=120)
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPE_CHOICES,
        default="full_time",
    )
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_LEVEL_CHOICES,
        default="junior",
    )
    required_skills = models.CharField(
        max_length=300,
        blank=True,
        help_text="Separate skills with commas (e.g. Python, Django, SQL)",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} at {self.company.name}"

    def skills_list(self):
        if not self.required_skills:
            return []
        return [skill.strip() for skill in self.required_skills.split(",") if skill.strip()]

    def salary_display(self):
        if self.salary_min is not None and self.salary_max is not None:
            return f"${self.salary_min:,} - ${self.salary_max:,}"
        if self.salary_min is not None:
            return f"From ${self.salary_min:,}"
        if self.salary_max is not None:
            return f"Up to ${self.salary_max:,}"
        return "Salary not specified"
