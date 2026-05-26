import uuid

from django.db import models

from users.models import User


class Role(models.Model):
    """Роль пользователя в системе (admin, manager, employee и т.д.)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.code


class Resource(models.Model):
    """Защищаемый ресурс приложения (projects, documents, reports)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "resources"

    def __str__(self):
        return self.code


class Action(models.Model):
    """Действие над ресурсом (list, read, create, update, delete)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)

    class Meta:
        db_table = "actions"

    def __str__(self):
        return self.code


class UserRole(models.Model):
    """Связь пользователя с ролью (M2M через промежуточную таблицу)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")

    class Meta:
        db_table = "user_roles"
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.email} -> {self.role.code}"


class RolePermission(models.Model):
    """
    Правило доступа: роль X может выполнять действие Y над ресурсом Z.
    Ядро системы авторизации (RBAC).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name="permissions"
    )
    resource = models.ForeignKey(
        Resource, on_delete=models.CASCADE, related_name="role_permissions"
    )
    action = models.ForeignKey(
        Action, on_delete=models.CASCADE, related_name="role_permissions"
    )

    class Meta:
        db_table = "role_permissions"
        unique_together = ("role", "resource", "action")

    def __str__(self):
        return f"{self.role.code}:{self.resource.code}:{self.action.code}"
