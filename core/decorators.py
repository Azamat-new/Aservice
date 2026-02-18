from functools import wraps

from django.http import HttpResponseForbidden
from django.shortcuts import redirect

from .models import Profile


def role_required(role):
    """Only allow users with the given profile role."""
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            try:
                if request.user.profile.role != role:
                    return HttpResponseForbidden('Нет доступа для данной роли.')
            except Profile.DoesNotExist:
                return HttpResponseForbidden('Профиль не найден.')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def verified_executor_required(view_func):
    """Only allow verified executors."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            profile = request.user.profile
        except Profile.DoesNotExist:
            return HttpResponseForbidden('Профиль не найден.')
        if profile.role != Profile.Role.EXECUTOR or not profile.is_verified:
            return HttpResponseForbidden('Доступ только для верифицированных исполнителей.')
        return view_func(request, *args, **kwargs)
    return _wrapped
