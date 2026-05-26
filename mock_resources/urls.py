from django.urls import path

from mock_resources.views import (
    DocumentListView,
    ProjectDetailView,
    ProjectListView,
    ReportListView,
)

urlpatterns = [
    path("mock/projects/", ProjectListView.as_view(), name="mock-projects"),
    path(
        "mock/projects/<int:project_id>/",
        ProjectDetailView.as_view(),
        name="mock-project-detail",
    ),
    path("mock/documents/", DocumentListView.as_view(), name="mock-documents"),
    path("mock/reports/", ReportListView.as_view(), name="mock-reports"),
]
