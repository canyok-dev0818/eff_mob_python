from rest_framework.exceptions import NotAuthenticated, PermissionDenied
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """
    Гарантирует разделение 401 (не аутентифицирован) и 403 (нет прав).
    """
    if isinstance(exc, PermissionDenied):
        request = context.get("request")
        user = getattr(request, "user", None) if request else None
        if not user or not getattr(user, "is_authenticated", False):
            exc = NotAuthenticated("Требуется аутентификация.")

    return exception_handler(exc, context)
