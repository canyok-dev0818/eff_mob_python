from django.urls import include, path

from config.views import api_root

urlpatterns = [
    path("api/", api_root, name="api-root"),
    path("api/", include("users.urls")),
    path("api/", include("access_control.urls")),
    path("api/", include("mock_resources.urls")),
]
