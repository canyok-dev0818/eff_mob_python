from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission

from access_control.services import user_has_permission, user_has_role


class HasResourcePermission(BasePermission):
    """
    Проверка доступа к ресурсу по кодам resource + action.
    View должен задать resource_code и action_code.
    Используется после IsAuthenticated401.
    """

    message = "У вас нет прав для выполнения этого действия."

    def has_permission(self, request, view):
        resource_code = getattr(view, "resource_code", None)
        action_code = getattr(view, "action_code", None)
        if not resource_code or not action_code:
            return False

        if not user_has_permission(request.user, resource_code, action_code):
            raise PermissionDenied(self.message)

        return True


class IsAdminRole(BasePermission):
    """Доступ только пользователям с ролью admin."""

    message = "Требуется роль администратора."

    def has_permission(self, request, view):
        if not user_has_role(request.user, "admin"):
            raise PermissionDenied(self.message)
        return True
