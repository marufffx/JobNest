from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import candidate_required, employer_required
from accounts.models import Company
from jobs.models import Job
from .forms import ApplicationForm
from .models import Application, SavedJob


@candidate_required
@require_POST
def apply_for_job_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)

    if Application.objects.filter(candidate=request.user, job=job).exists():
        messages.info(request, "You have already applied for this vacancy.")
        return redirect("jobs:job_detail", pk=job.pk)

    form = ApplicationForm(request.POST)
    if form.is_valid():
        application = form.save(commit=False)
        application.candidate = request.user
        application.job = job
        try:
            application.save()
            messages.success(request, f"Your application for '{job.title}' has been submitted.")
        except IntegrityError:
            messages.info(request, "You have already applied for this vacancy.")
    else:
        messages.error(request, "Could not submit your application. Please check the form.")

    return redirect("jobs:job_detail", pk=job.pk)


@candidate_required
def my_applications_view(request):
    status_filter = request.GET.get("status", "").strip()
    applications = Application.objects.filter(candidate=request.user).select_related(
        "job", "job__company"
    )
    if status_filter in dict(Application.STATUS_CHOICES):
        applications = applications.filter(status=status_filter)

    return render(
        request,
        "dashboard/my_applications.html",
        {
            "applications": applications,
            "status_filter": status_filter,
            "status_choices": Application.STATUS_CHOICES,
        },
    )


@candidate_required
def saved_jobs_view(request):
    saved_items = SavedJob.objects.filter(candidate=request.user).select_related(
        "job", "job__company"
    )
    return render(
        request,
        "dashboard/saved_jobs.html",
        {"saved_items": saved_items},
    )


@candidate_required
@require_POST
def toggle_save_job_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    saved_item = SavedJob.objects.filter(candidate=request.user, job=job).first()

    if saved_item:
        saved_item.delete()
        is_saved = False
        msg = "Removed from saved jobs."
    else:
        SavedJob.objects.create(candidate=request.user, job=job)
        is_saved = True
        msg = "Job saved to favorites."

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"saved": is_saved, "message": msg})

    messages.info(request, msg)
    next_url = request.POST.get("next")
    if next_url:
        return redirect(next_url)
    return redirect("jobs:job_detail", pk=job.pk)


@employer_required
def employer_dashboard_view(request):
    company, _ = Company.objects.get_or_create(
        employer=request.user,
        defaults={"name": f"{request.user.username}'s Company"},
    )

    jobs = (
        Job.objects.filter(company=company)
        .annotate(applicant_count=Count("applications"))
        .order_by("-created_at")
    )

    recent_applications = (
        Application.objects.filter(job__company=company)
        .select_related("candidate", "candidate__profile", "job")
        .order_by("-created_at")
    )

    status_filter = request.GET.get("status", "").strip()
    if status_filter in dict(Application.STATUS_CHOICES):
        recent_applications = recent_applications.filter(status=status_filter)

    total_applications = Application.objects.filter(job__company=company).count()
    pending_count = Application.objects.filter(
        job__company=company, status=Application.STATUS_PENDING
    ).count()

    return render(
        request,
        "dashboard/employer_dashboard.html",
        {
            "company": company,
            "jobs": jobs,
            "applications": recent_applications,
            "total_jobs": jobs.count(),
            "total_applications": total_applications,
            "pending_count": pending_count,
            "status_filter": status_filter,
            "status_choices": Application.STATUS_CHOICES,
        },
    )


@employer_required
def job_applications_view(request, job_id):
    job = get_object_or_404(Job.objects.select_related("company"), pk=job_id)

    if job.company.employer_id != request.user.id:
        messages.error(request, "You do not have permission to view applications for this job.")
        return redirect("applications:employer_dashboard")

    applications = (
        Application.objects.filter(job=job)
        .select_related("candidate", "candidate__profile")
        .order_by("-created_at")
    )

    return render(
        request,
        "dashboard/job_applications.html",
        {
            "job": job,
            "applications": applications,
            "status_choices": Application.STATUS_CHOICES,
        },
    )


@employer_required
@require_POST
def update_application_status_view(request, application_id):
    application = get_object_or_404(
        Application.objects.select_related("job", "job__company", "candidate"),
        pk=application_id,
    )

    if application.job.company.employer_id != request.user.id:
        messages.error(request, "You can only manage applications for your own vacancies.")
        return redirect("applications:employer_dashboard")

    new_status = request.POST.get("status", "").strip()
    valid_statuses = dict(Application.STATUS_CHOICES)

    if new_status not in valid_statuses:
        messages.error(request, "Invalid application status selected.")
    else:
        application.status = new_status
        application.save(update_fields=["status"])
        messages.success(
            request,
            f"Updated {application.candidate.username}'s application status to {valid_statuses[new_status]}.",
        )

    next_url = request.POST.get("next")
    if next_url:
        return redirect(next_url)
    return redirect("applications:employer_dashboard")
