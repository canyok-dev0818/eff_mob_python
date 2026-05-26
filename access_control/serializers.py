from rest_framework import serializers

from access_control.models import Action, Resource, Role, RolePermission


class ActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Action
        fields = ("id", "code", "name")


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ("id", "code", "name", "description")


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "code", "name", "description")


class RolePermissionSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    resource = ResourceSerializer(read_only=True)
    action = ActionSerializer(read_only=True)
    role_id = serializers.UUIDField(write_only=True, required=False)
    resource_id = serializers.UUIDField(write_only=True, required=False)
    action_id = serializers.UUIDField(write_only=True, required=False)

    class Meta:
        model = RolePermission
        fields = (
            "id",
            "role",
            "resource",
            "action",
            "role_id",
            "resource_id",
            "action_id",
        )
        read_only_fields = ("id",)


class RolePermissionCreateSerializer(serializers.Serializer):
    role_id = serializers.UUIDField()
    resource_id = serializers.UUIDField()
    action_id = serializers.UUIDField()

    def create(self, validated_data):
        return RolePermission.objects.create(**validated_data)

    def validate(self, attrs):
        if RolePermission.objects.filter(**attrs).exists():
            raise serializers.ValidationError("Такое правило уже существует.")
        return attrs


class UserRoleAssignSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    role_id = serializers.UUIDField()
