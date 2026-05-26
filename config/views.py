from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    """Корень API — список доступных endpoints."""
    base = request.build_absolute_uri("/api/")
    return Response(
        {
            "message": "Auth & RBAC API",
            "endpoints": {
                "auth": {
                    "register": f"{base}auth/register/",
                    "login": f"{base}auth/login/",
                    "logout": f"{base}auth/logout/",
                },
                "users": {
                    "profile": f"{base}users/me/",
                    "delete_account": f"{base}users/me/delete/",
                },
                "admin": {
                    "roles": f"{base}admin/roles/",
                    "resources": f"{base}admin/resources/",
                    "actions": f"{base}admin/actions/",
                    "permissions": f"{base}admin/permissions/",
                    "user_roles": f"{base}admin/user-roles/",
                },
                "mock": {
                    "projects": f"{base}mock/projects/",
                    "documents": f"{base}mock/documents/",
                    "reports": f"{base}mock/reports/",
                },
            },
        }
    )
