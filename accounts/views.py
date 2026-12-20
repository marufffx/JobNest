import os
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from applications.models import Application
from .decorators import candidate_required, employer_required
from .forms import (
    CandidateProfileForm,
    CompanyProfileForm,
    LoginForm,
    RegistrationForm,
    UserBasicForm,
)
from .models import Company, Profile


def register_view(request):
    if request.user.is_authenticated:
        return redirect("jobs:home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to Job.Nest! Your account has been created.")
            if user.profile.is_employer:
                return redirect("applications:employer_dashboard")
            return redirect("accounts:candidate_profile")
    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("jobs:home")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            Profile.objects.get_or_create(user=user)
            messages.success(request, f"Logged in as {user.username}.")
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url:
                return redirect(next_url)
            if user.profile.is_employer:
                return redirect("applications:employer_dashboard")
            return redirect("jobs:home")
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been logged out.")
    return redirect("jobs:home")


@candidate_required
def candidate_profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        user_form = UserBasicForm(request.POST, instance=request.user)
        profile_form = CandidateProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:candidate_profile")
    else:
        user_form = UserBasicForm(instance=request.user)
        profile_form = CandidateProfileForm(instance=profile)

    return render(
        request,
        "accounts/candidate_profile.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "profile": profile,
        },
    )


@employer_required
def company_profile_view(request):
    company, _ = Company.objects.get_or_create(
        employer=request.user,
        defaults={"name": f"{request.user.username}'s Company"},
    )

    if request.method == "POST":
        form = CompanyProfileForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile saved.")
            return redirect("accounts:company_profile")
    else:
        form = CompanyProfileForm(instance=company)

    return render(
        request,
        "accounts/company_profile.html",
        {"form": form, "company": company},
    )


@employer_required
def candidate_public_profile_view(request, user_id):
    candidate = get_object_or_404(User, pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=candidate)

    if not profile.is_candidate:
        raise Http404("Candidate profile not found.")

    has_applied = Application.objects.filter(
        candidate=candidate,
        job__company__employer=request.user,
    ).exists()

    if not has_applied:
        messages.warning(
            request,
            "You can only view profiles of candidates who applied to your vacancies.",
        )
        return redirect("applications:employer_dashboard")

    candidate_applications = Application.objects.filter(
        candidate=candidate,
        job__company__employer=request.user,
    ).select_related("job")

    return render(
        request,
        "accounts/candidate_public_profile.html",
        {
            "candidate": candidate,
            "profile": profile,
            "candidate_applications": candidate_applications,
        },
    )


@login_required
def download_cv_view(request, user_id):
    candidate = get_object_or_404(User, pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=candidate)

    is_owner = request.user.pk == candidate.pk
    is_authorized_employer = (
        request.user.profile.is_employer
        and Application.objects.filter(
            candidate=candidate,
            job__company__employer=request.user,
        ).exists()
    )

    if not (is_owner or is_authorized_employer):
        messages.error(request, "You do not have permission to download this CV.")
        return redirect("jobs:home")

    if not profile.cv or not os.path.exists(profile.cv.path):
        messages.error(request, "CV file is not available.")
        if is_owner:
            return redirect("accounts:candidate_profile")
        return redirect("applications:employer_dashboard")

    return FileResponse(
        open(profile.cv.path, "rb"),
        as_attachment=True,
        filename=profile.cv_filename(),
    )
