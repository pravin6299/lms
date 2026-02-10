from rest_framework import permissions

from .models import User

__all__ = ['IsLibrarian', 'IsOwnerOrReadOnly']


class IsLibrarian(permissions.BasePermission):
    """Only librarians can do write/delete. Others get 403."""

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return getattr(request.user, 'role', None) == User.Role.LIBRARIAN


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Only the owner can edit/delete; anyone authenticated can read."""

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True
        return getattr(obj, 'user', None) == request.user
