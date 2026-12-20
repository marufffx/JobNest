from django.urls import path
from . import views

app_name = "applications"

urlpatterns = [
    path("apply/<int:job_id>/", views.apply_for_job_view, name="apply_job"),
    path("my/", views.my_applications_view, name="my_applications"),
    path("saved/", views.saved_jobs_view, name="saved_jobs"),
    path("saved/toggle/<int:job_id>/", views.toggle_save_job_view, name="toggle_save_job"),
    path("dashboard/", views.employer_dashboard_view, name="employer_dashboard"),
    path("dashboard/job/<int:job_id>/", views.job_applications_view, name="job_applications"),
    path("status/<int:application_id>/", views.update_application_status_view, name="update_status"),
]
