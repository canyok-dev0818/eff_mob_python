from django.urls import path

from users.views import (
    DeleteAccountView,
    LoginView,
    LogoutView,
    ProfileView,
    RegisterView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("users/me/", ProfileView.as_view(), name="profile"),
    path("users/me/delete/", DeleteAccountView.as_view(), name="delete-account"),
]
