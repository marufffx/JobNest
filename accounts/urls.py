from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.candidate_profile_view, name="candidate_profile"),
    path("company/", views.company_profile_view, name="company_profile"),
    path("candidates/<int:user_id>/", views.candidate_public_profile_view, name="candidate_public_profile"),
    path("candidates/<int:user_id>/cv/", views.download_cv_view, name="download_cv"),
]
