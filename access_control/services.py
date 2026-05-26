from access_control.models import RolePermission, UserRole


def user_has_permission(user, resource_code: str, action_code: str) -> bool:
    """
    Проверяет, есть ли у пользователя право на действие над ресурсом.
    Логика: user -> user_roles -> role_permissions (resource + action).
    """
    role_ids = UserRole.objects.filter(user=user).values_list("role_id", flat=True)
    if not role_ids:
        return False

    return RolePermission.objects.filter(
        role_id__in=role_ids,
        resource__code=resource_code,
        action__code=action_code,
    ).exists()


def user_has_role(user, role_code: str) -> bool:
    return UserRole.objects.filter(user=user, role__code=role_code).exists()
