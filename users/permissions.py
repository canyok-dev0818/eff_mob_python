from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import BasePermission


class IsAuthenticated401(BasePermission):
    """Возвращает 401, если пользователь не идентифицирован."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not getattr(user, "is_authenticated", False):
            raise NotAuthenticated("Требуется аутентификация.")
        return True
