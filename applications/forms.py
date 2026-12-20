from django import forms
from .models import Application


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["cover_letter"]
        widgets = {
            "cover_letter": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Write a brief cover letter explaining why you are a good fit for this role (optional)...",
                }
            )
        }
        labels = {
            "cover_letter": "Cover letter",
        }
