from django.urls import path

from access_control.views import (
    AdminActionListView,
    AdminPermissionDetailView,
    AdminPermissionListView,
    AdminResourceListView,
    AdminRoleListView,
    AdminUserRoleView,
)

urlpatterns = [
    path("admin/roles/", AdminRoleListView.as_view(), name="admin-roles"),
    path("admin/resources/", AdminResourceListView.as_view(), name="admin-resources"),
    path("admin/actions/", AdminActionListView.as_view(), name="admin-actions"),
    path(
        "admin/permissions/",
        AdminPermissionListView.as_view(),
        name="admin-permissions",
    ),
    path(
        "admin/permissions/<uuid:permission_id>/",
        AdminPermissionDetailView.as_view(),
        name="admin-permission-detail",
    ),
    path("admin/user-roles/", AdminUserRoleView.as_view(), name="admin-user-roles"),
]
