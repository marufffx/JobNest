from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import employer_required
from accounts.models import Company
from applications.forms import ApplicationForm
from applications.models import Application, SavedJob
from .forms import JobForm
from .models import Job


def home_view(request):
    jobs_qs = Job.objects.select_related("company").all()

    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    location = request.GET.get("location", "").strip()
    employment_type = request.GET.get("employment_type", "").strip()
    salary_min_raw = request.GET.get("salary_min", "").strip()
    salary_max_raw = request.GET.get("salary_max", "").strip()

    if q:
        jobs_qs = jobs_qs.filter(
            Q(title__icontains=q)
            | Q(company__name__icontains=q)
            | Q(required_skills__icontains=q)
            | Q(description__icontains=q)
        )

    if category:
        jobs_qs = jobs_qs.filter(category=category)

    if location:
        jobs_qs = jobs_qs.filter(location__icontains=location)

    if employment_type:
        jobs_qs = jobs_qs.filter(employment_type=employment_type)

    if salary_min_raw:
        try:
            min_val = int(salary_min_raw)
            jobs_qs = jobs_qs.filter(
                Q(salary_max__gte=min_val)
                | (Q(salary_max__isnull=True) & Q(salary_min__gte=min_val))
            )
        except ValueError:
            pass

    if salary_max_raw:
        try:
            max_val = int(salary_max_raw)
            jobs_qs = jobs_qs.filter(
                Q(salary_min__lte=max_val)
                | (Q(salary_min__isnull=True) & Q(salary_max__lte=max_val))
            )
        except ValueError:
            pass

    total_count = jobs_qs.count()
    paginator = Paginator(jobs_qs, 8)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    saved_job_ids = set()
    if request.user.is_authenticated and hasattr(request.user, "profile") and request.user.profile.is_candidate:
        saved_job_ids = set(
            SavedJob.objects.filter(candidate=request.user).values_list("job_id", flat=True)
        )

    query_params = request.GET.copy()
    if "page" in query_params:
        query_params.pop("page")

    has_filters = any([q, category, location, employment_type, salary_min_raw, salary_max_raw])

    return render(
        request,
        "home.html",
        {
            "page_obj": page_obj,
            "total_count": total_count,
            "saved_job_ids": saved_job_ids,
            "categories": Job.CATEGORY_CHOICES,
            "employment_types": Job.EMPLOYMENT_TYPE_CHOICES,
            "filters": {
                "q": q,
                "category": category,
                "location": location,
                "employment_type": employment_type,
                "salary_min": salary_min_raw,
                "salary_max": salary_max_raw,
            },
            "has_filters": has_filters,
            "query_string": query_params.urlencode(),
        },
    )


def job_detail_view(request, pk):
    job = get_object_or_404(Job.objects.select_related("company"), pk=pk)

    has_applied = False
    existing_application = None
    is_saved = False
    is_owner = False
    apply_form = ApplicationForm()

    if request.user.is_authenticated and hasattr(request.user, "profile"):
        if request.user.profile.is_candidate:
            existing_application = Application.objects.filter(
                candidate=request.user, job=job
            ).first()
            has_applied = existing_application is not None
            is_saved = SavedJob.objects.filter(candidate=request.user, job=job).exists()
        elif request.user.profile.is_employer:
            is_owner = job.company.employer_id == request.user.id

    return render(
        request,
        "jobs/job_detail.html",
        {
            "job": job,
            "has_applied": has_applied,
            "existing_application": existing_application,
            "is_saved": is_saved,
            "is_owner": is_owner,
            "apply_form": apply_form,
        },
    )


@employer_required
def job_create_view(request):
    company, _ = Company.objects.get_or_create(
        employer=request.user,
        defaults={"name": f"{request.user.username}'s Company"},
    )

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            messages.success(request, f"Vacancy '{job.title}' has been published.")
            return redirect("applications:employer_dashboard")
    else:
        form = JobForm()

    return render(request, "jobs/job_create.html", {"form": form, "company": company})


@employer_required
def job_edit_view(request, pk):
    job = get_object_or_404(Job.objects.select_related("company"), pk=pk)

    if job.company.employer_id != request.user.id:
        messages.error(request, "You can only edit your own job vacancies.")
        return redirect("applications:employer_dashboard")

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f"Vacancy '{job.title}' has been updated.")
            return redirect("applications:employer_dashboard")
    else:
        form = JobForm(instance=job)

    return render(request, "jobs/job_edit.html", {"form": form, "job": job})


@employer_required
def job_delete_view(request, pk):
    job = get_object_or_404(Job.objects.select_related("company"), pk=pk)

    if job.company.employer_id != request.user.id:
        messages.error(request, "You can only delete your own job vacancies.")
        return redirect("applications:employer_dashboard")

    if request.method == "POST":
        title = job.title
        job.delete()
        messages.success(request, f"Vacancy '{title}' has been deleted.")
        return redirect("applications:employer_dashboard")

    return render(request, "jobs/job_confirm_delete.html", {"job": job})
