from django.urls import path
from . import views

app_name = "jobs"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("jobs/create/", views.job_create_view, name="job_create"),
    path("jobs/<int:pk>/", views.job_detail_view, name="job_detail"),
    path("jobs/<int:pk>/edit/", views.job_edit_view, name="job_edit"),
    path("jobs/<int:pk>/delete/", views.job_delete_view, name="job_delete"),
]
