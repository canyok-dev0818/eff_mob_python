from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from access_control.models import Action, Resource, Role, RolePermission, UserRole
from access_control.permissions import IsAdminRole
from access_control.serializers import (
    ActionSerializer,
    ResourceSerializer,
    RolePermissionCreateSerializer,
    RolePermissionSerializer,
    RoleSerializer,
    UserRoleAssignSerializer,
)
from users.models import User
from users.permissions import IsAuthenticated401


class AdminRoleListView(APIView):
    permission_classes = [IsAuthenticated401, IsAdminRole]

    def get(self, request):
        return Response(RoleSerializer(Role.objects.all(), many=True).data)


class AdminResourceListView(APIView):
    permission_classes = [IsAuthenticated401, IsAdminRole]

    def get(self, request):
        return Response(ResourceSerializer(Resource.objects.all(), many=True).data)


class AdminActionListView(APIView):
    permission_classes = [IsAuthenticated401, IsAdminRole]

    def get(self, request):
        return Response(ActionSerializer(Action.objects.all(), many=True).data)


class AdminPermissionListView(APIView):
    """Получение и создание правил доступа (роль + ресурс + действие)."""

    permission_classes = [IsAuthenticated401, IsAdminRole]

    def get(self, request):
        permissions = RolePermission.objects.select_related(
            "role", "resource", "action"
        ).all()
        return Response(RolePermissionSerializer(permissions, many=True).data)

    def post(self, request):
        serializer = RolePermissionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        permission = serializer.save()
        permission = RolePermission.objects.select_related(
            "role", "resource", "action"
        ).get(pk=permission.pk)
        return Response(
            RolePermissionSerializer(permission).data,
            status=status.HTTP_201_CREATED,
        )


class AdminPermissionDetailView(APIView):
    """Удаление правила доступа."""

    permission_classes = [IsAuthenticated401, IsAdminRole]

    def delete(self, request, permission_id):
        try:
            permission = RolePermission.objects.get(pk=permission_id)
        except RolePermission.DoesNotExist:
            return Response(
                {"detail": "Правило не найдено."},
                status=status.HTTP_404_NOT_FOUND,
            )
        permission.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminUserRoleView(APIView):
    """Назначение роли пользователю."""

    permission_classes = [IsAuthenticated401, IsAdminRole]

    def post(self, request):
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_id = serializer.validated_data["user_id"]
        role_id = serializer.validated_data["role_id"]

        try:
            user = User.objects.get(pk=user_id, is_active=True)
        except User.DoesNotExist:
            return Response(
                {"detail": "Пользователь не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            role = Role.objects.get(pk=role_id)
        except Role.DoesNotExist:
            return Response(
                {"detail": "Роль не найдена."},
                status=status.HTTP_404_NOT_FOUND,
            )

        user_role, created = UserRole.objects.get_or_create(user=user, role=role)
        return Response(
            {
                "id": str(user_role.id),
                "user_id": str(user.id),
                "role": RoleSerializer(role).data,
                "created": created,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request):
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        deleted, _ = UserRole.objects.filter(
            user_id=serializer.validated_data["user_id"],
            role_id=serializer.validated_data["role_id"],
        ).delete()
        if not deleted:
            return Response(
                {"detail": "Назначение роли не найдено."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
