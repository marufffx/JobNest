from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from .models import Profile


def candidate_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if not profile.is_candidate:
            messages.warning(request, "This section is available to candidate accounts only.")
            return redirect("applications:employer_dashboard")
        return view_func(request, *args, **kwargs)
    return wrapper


def employer_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if not profile.is_employer:
            messages.warning(request, "This section is available to employer accounts only.")
            return redirect("jobs:home")
        return view_func(request, *args, **kwargs)
    return wrapper
