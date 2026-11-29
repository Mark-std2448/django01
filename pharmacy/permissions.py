import time

from rest_framework.permissions import SAFE_METHODS, BasePermission

from pharmacy.models import Profile


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_superuser


class PharmacistOrAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return hasattr(user, "profile") and user.profile.role == Profile.Role.PHARMACIST


class TotpRequired(BasePermission):
    message = "Вы двойную авторизацию не прошли"

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not request.session.get("totp_activated", False):
            return False
        return request.session.get("totp_timeout", 0) > time.time()
