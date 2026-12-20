from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Company, Profile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=80, required=False, label="First name")
    last_name = forms.CharField(max_length=80, required=False, label="Last name")
    role = forms.ChoiceField(
        choices=Profile.ROLE_CHOICES,
        widget=forms.RadioSelect,
        initial=Profile.ROLE_CANDIDATE,
        label="Account type",
    )
    company_name = forms.CharField(
        max_length=150,
        required=False,
        label="Company name",
        help_text="Required if you are registering as an employer.",
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "company_name",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        company_name = cleaned_data.get("company_name", "").strip()
        if role == Profile.ROLE_EMPLOYER and not company_name:
            self.add_error("company_name", "Please enter your company name.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data.get("first_name", "").strip()
        user.last_name = self.cleaned_data.get("last_name", "").strip()
        if commit:
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.role = self.cleaned_data["role"]
            profile.save()
            if profile.is_employer:
                Company.objects.get_or_create(
                    employer=user,
                    defaults={"name": self.cleaned_data["company_name"].strip()},
                )
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput(attrs={"placeholder": "Enter your username"}),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Enter your password"}),
    )


class UserBasicForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email address is already in use.")
        return email


class CandidateProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "location", "bio", "skills", "education", "experience", "cv"]
        widgets = {
            "phone": forms.TextInput(attrs={"placeholder": "+1 555 123 4567"}),
            "location": forms.TextInput(attrs={"placeholder": "City, Country"}),
            "bio": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Write a short summary about yourself..."}
            ),
            "skills": forms.TextInput(
                attrs={"placeholder": "Python, Django, SQL, HTML, CSS"}
            ),
            "education": forms.Textarea(
                attrs={"rows": 3, "placeholder": "University, degree, graduation year..."}
            ),
            "experience": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Previous roles, internships, or projects..."}
            ),
        }


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "location", "website", "description", "logo"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Company name"}),
            "location": forms.TextInput(attrs={"placeholder": "Headquarters or city"}),
            "website": forms.URLInput(attrs={"placeholder": "https://example.com"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Describe what your company does..."}
            ),
        }
