from rest_framework.response import Response
from rest_framework.views import APIView

from access_control.permissions import HasResourcePermission
from users.permissions import IsAuthenticated401


MOCK_PROJECTS = [
    {"id": 1, "title": "Внедрение CRM", "status": "active"},
    {"id": 2, "title": "Миграция на PostgreSQL", "status": "planning"},
    {"id": 3, "title": "Редизайн портала", "status": "completed"},
]

MOCK_DOCUMENTS = [
    {"id": 101, "title": "Техническое задание", "type": "spec"},
    {"id": 102, "title": "Договор с подрядчиком", "type": "contract"},
    {"id": 103, "title": "Отчёт за Q1", "type": "report"},
]

MOCK_REPORTS = [
    {"id": 201, "name": "Финансовый отчёт", "period": "2025-Q1"},
    {"id": 202, "name": "Отчёт по KPI", "period": "2025-Q1"},
    {"id": 203, "name": "Аналитика продаж", "period": "2025-Q2"},
]


class ProjectListView(APIView):
    """
    Mock-ресурс «Проекты».
    Требует permission: resource=projects, action=list.
    """

    permission_classes = [IsAuthenticated401, HasResourcePermission]
    resource_code = "projects"
    action_code = "list"

    def get(self, request):
        return Response({"results": MOCK_PROJECTS})


class DocumentListView(APIView):
    """Mock-ресурс «Документы». Требует projects:list не подходит — documents:list."""

    permission_classes = [IsAuthenticated401, HasResourcePermission]
    resource_code = "documents"
    action_code = "list"

    def get(self, request):
        return Response({"results": MOCK_DOCUMENTS})


class ReportListView(APIView):
    """Mock-ресурс «Отчёты». Требует reports:read."""

    permission_classes = [IsAuthenticated401, HasResourcePermission]
    resource_code = "reports"
    action_code = "read"

    def get(self, request):
        return Response({"results": MOCK_REPORTS})


class ProjectDetailView(APIView):
    """Mock-ресурс: чтение одного проекта. Требует projects:read."""

    permission_classes = [IsAuthenticated401, HasResourcePermission]
    resource_code = "projects"
    action_code = "read"

    def get(self, request, project_id):
        project = next(
            (p for p in MOCK_PROJECTS if p["id"] == int(project_id)),
            None,
        )
        if project is None:
            return Response({"detail": "Проект не найден."}, status=404)
        return Response(project)
