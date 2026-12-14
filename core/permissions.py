from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Only users with role ADMIN can use this API."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'ADMIN'


class IsHealthPostRole(BasePermission):
    """Only users with role HEALTHPOST can use this API."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'HEALTHPOST'