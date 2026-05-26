from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from users.serializers import (
    LoginSerializer,
    LogoutSerializer,
    ProfileSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
)
from users.tokens import create_access_token, create_refresh_token, revoke_refresh_token


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        access = create_access_token(user)
        refresh, _ = create_refresh_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "access_token": access,
                "refresh_token": refresh,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        access = create_access_token(user)
        refresh, _ = create_refresh_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "access_token": access,
                "refresh_token": refresh,
            }
        )


class LogoutView(APIView):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        revoke_refresh_token(serializer.validated_data["refresh_token"])
        return Response({"detail": "Вы успешно вышли из системы."})


class ProfileView(APIView):
    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(ProfileSerializer(request.user).data)


class DeleteAccountView(APIView):
    def delete(self, request):
        user = request.user
        user.is_active = False
        user.deleted_at = timezone.now()
        user.save(update_fields=["is_active", "deleted_at", "updated_at"])

        refresh_token = request.data.get("refresh_token")
        if refresh_token:
            try:
                revoke_refresh_token(refresh_token)
            except Exception:
                pass

        return Response(
            {"detail": "Аккаунт деактивирован."},
            status=status.HTTP_200_OK,
        )
