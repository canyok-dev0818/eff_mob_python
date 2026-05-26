from django.core.management.base import BaseCommand

from access_control.models import Action, Resource, Role, RolePermission, UserRole
from users.models import User
from users.passwords import hash_password


class Command(BaseCommand):
    help = "Заполняет БД тестовыми ролями, правами и пользователями."

    def handle(self, *args, **options):
        roles = {
            "admin": Role.objects.get_or_create(
                code="admin",
                defaults={"name": "Администратор", "description": "Полный доступ"},
            )[0],
            "manager": Role.objects.get_or_create(
                code="manager",
                defaults={
                    "name": "Менеджер",
                    "description": "Доступ к проектам и документам",
                },
            )[0],
            "employee": Role.objects.get_or_create(
                code="employee",
                defaults={
                    "name": "Сотрудник",
                    "description": "Ограниченный доступ",
                },
            )[0],
        }

        resources = {
            "projects": Resource.objects.get_or_create(
                code="projects",
                defaults={"name": "Проекты", "description": "Бизнес-проекты"},
            )[0],
            "documents": Resource.objects.get_or_create(
                code="documents",
                defaults={"name": "Документы", "description": "Документы компании"},
            )[0],
            "reports": Resource.objects.get_or_create(
                code="reports",
                defaults={"name": "Отчёты", "description": "Аналитические отчёты"},
            )[0],
        }

        actions = {
            "list": Action.objects.get_or_create(
                code="list", defaults={"name": "Просмотр списка"}
            )[0],
            "read": Action.objects.get_or_create(
                code="read", defaults={"name": "Чтение"}
            )[0],
            "create": Action.objects.get_or_create(
                code="create", defaults={"name": "Создание"}
            )[0],
            "update": Action.objects.get_or_create(
                code="update", defaults={"name": "Изменение"}
            )[0],
            "delete": Action.objects.get_or_create(
                code="delete", defaults={"name": "Удаление"}
            )[0],
        }

        permission_matrix = [
            ("admin", "projects", "list"),
            ("admin", "projects", "read"),
            ("admin", "projects", "create"),
            ("admin", "projects", "update"),
            ("admin", "projects", "delete"),
            ("admin", "documents", "list"),
            ("admin", "documents", "read"),
            ("admin", "reports", "read"),
            ("manager", "projects", "list"),
            ("manager", "projects", "read"),
            ("manager", "documents", "list"),
            ("employee", "projects", "list"),
        ]

        for role_code, resource_code, action_code in permission_matrix:
            RolePermission.objects.get_or_create(
                role=roles[role_code],
                resource=resources[resource_code],
                action=actions[action_code],
            )

        users_data = [
            {
                "email": "admin@test.local",
                "password": "Admin12345",
                "first_name": "Иван",
                "last_name": "Админов",
                "patronymic": "Иванович",
                "roles": ["admin"],
            },
            {
                "email": "manager@test.local",
                "password": "Manager12345",
                "first_name": "Пётр",
                "last_name": "Менеджеров",
                "patronymic": "Петрович",
                "roles": ["manager"],
            },
            {
                "email": "employee@test.local",
                "password": "Employee12345",
                "first_name": "Сергей",
                "last_name": "Сотрудников",
                "patronymic": "Сергеевич",
                "roles": ["employee"],
            },
        ]

        for data in users_data:
            roles_list = data.pop("roles")
            password = data.pop("password")
            user, created = User.objects.get_or_create(
                email=data["email"],
                defaults={**data, "password_hash": hash_password(password)},
            )
            if not created:
                user.is_active = True
                user.deleted_at = None
                user.password_hash = hash_password(password)
                user.save(
                    update_fields=[
                        "is_active",
                        "deleted_at",
                        "password_hash",
                        "updated_at",
                    ]
                )
                self.stdout.write(f"Reset test user: {user.email}")
            else:
                self.stdout.write(self.style.SUCCESS(f"Created user: {user.email}"))

            for role_code in roles_list:
                UserRole.objects.get_or_create(user=user, role=roles[role_code])

        self.stdout.write(self.style.SUCCESS("Seed data loaded successfully."))
        self.stdout.write("Test accounts:")
        self.stdout.write("  admin@test.local / Admin12345")
        self.stdout.write("  manager@test.local / Manager12345")
        self.stdout.write("  employee@test.local / Employee12345")
