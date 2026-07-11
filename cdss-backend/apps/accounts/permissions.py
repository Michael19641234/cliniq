from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.models import User


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.ADMIN)


class IsDoctor(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.DOCTOR)


class IsDoctorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.DOCTOR, User.Role.ADMIN)
        )


class IsClinicianOrPatientSelf(BasePermission):
    """Doctors/admins may submit a consultation for any patient; a PATIENT
    may only submit a self-check, which the view restricts to their own
    linked Patient record."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.DOCTOR, User.Role.ADMIN, User.Role.PATIENT)
        )


class IsNurseReadOnly(BasePermission):
    """Nurses may only issue safe (read-only) requests; doctors/admins get full access."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == User.Role.NURSE:
            return request.method in SAFE_METHODS
        return request.user.role in (User.Role.DOCTOR, User.Role.ADMIN)


class IsAssignedDoctorOrAdmin(BasePermission):
    """Object-level check: only the patient's assigned doctor or an admin may write."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if request.user.role == User.Role.ADMIN:
            return True
        assigned_doctor_id = getattr(obj, "assigned_doctor_id", None)
        return assigned_doctor_id == request.user.id
