from django import forms
from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "category",
            "location",
            "employment_type",
            "experience_level",
            "salary_min",
            "salary_max",
            "required_skills",
            "description",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Junior Python Developer"}),
            "location": forms.TextInput(attrs={"placeholder": "e.g. New York, NY or Remote"}),
            "salary_min": forms.NumberInput(attrs={"placeholder": "e.g. 2500", "min": "0"}),
            "salary_max": forms.NumberInput(attrs={"placeholder": "e.g. 4000", "min": "0"}),
            "required_skills": forms.TextInput(
                attrs={"placeholder": "Python, Django, SQL, Git"}
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 8,
                    "placeholder": "Describe responsibilities, requirements, and what the role offers...",
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get("salary_min")
        salary_max = cleaned_data.get("salary_max")
        if salary_min is not None and salary_max is not None and salary_min > salary_max:
            self.add_error(
                "salary_max",
                "Maximum salary must be greater than or equal to minimum salary.",
            )
        return cleaned_data
