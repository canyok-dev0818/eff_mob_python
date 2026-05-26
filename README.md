# Система аутентификации и авторизации (DRF + PostgreSQL)

Тестовое задание: собственная система доступа к ресурсам без использования встроенной аутентификации Django (`django.contrib.auth`).

## Стек

- Python 3.11+
- Django 5 + Django REST Framework
- PostgreSQL 16
- JWT (PyJWT) + bcrypt для паролей

## Быстрый старт

```bash
# 1. PostgreSQL
docker compose up -d

# 2. Виртуальное окружение
# Если .venv уже есть — повторно создавать не нужно, только activate.
# Если была ошибка "Unable to copy venvlauncher.exe" — остановите runserver
# и выполните: .\scripts\setup-venv.ps1
.\scripts\setup-venv.ps1        # Windows (безопасное создание .venv)
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Настройки
copy .env.example .env

# 4. Миграции и тестовые данные
python manage.py migrate
python manage.py seed_data

# 5. Запуск
python manage.py runserver
```

## Схема системы разграничения доступа (RBAC)

Используется модель **Role-Based Access Control**: права назначаются не напрямую пользователю, а через роли.

### Сущности

| Таблица | Назначение |
|---------|------------|
| `users` | Учётные записи (ФИО, email, хеш пароля, `is_active`) |
| `auth_tokens` | Refresh-сессии (JTI) для logout |
| `roles` | Роли: `admin`, `manager`, `employee` |
| `resources` | Защищаемые ресурсы: `projects`, `documents`, `reports` |
| `actions` | Действия: `list`, `read`, `create`, `update`, `delete` |
| `user_roles` | Связь пользователь ↔ роль (M:N) |
| `role_permissions` | Правило: **роль** может выполнить **действие** над **ресурсом** |

### Логика проверки доступа

```
Запрос → Bearer JWT (access) → идентификация пользователя (аутентификация)
       → user_roles → role_permissions
       → есть (resource, action)? → 200 OK
       → нет? → 403 Forbidden
       → нет токена / невалидный токен? → 401 Unauthorized
```

### Матрица прав (тестовые данные)

| Роль | projects:list | projects:read | documents:list | reports:read |
|------|:---:|:---:|:---:|:---:|
| admin | ✓ | ✓ | ✓ | ✓ |
| manager | ✓ | ✓ | ✓ | — |
| employee | ✓ | — | — | — |

## Аутентификация (собственная реализация)

- **Регистрация / login** — собственные view, без `django.contrib.auth`.
- **Пароли** — bcrypt (`users/passwords.py`).
- **Идентификация** — JWT access-токен в заголовке `Authorization: Bearer <token>`.
- **Logout** — отзыв refresh-токена в таблице `auth_tokens` (`revoked_at`).
- **Мягкое удаление** — `is_active=False`, `deleted_at` заполнен; login запрещён.

## API

### Пользователь (без роли admin)

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register/` | Регистрация |
| POST | `/api/auth/login/` | Вход |
| POST | `/api/auth/logout/` | Выход (`refresh_token` в body) |
| GET | `/api/users/me/` | Профиль |
| PATCH | `/api/users/me/` | Обновление профиля |
| DELETE | `/api/users/me/delete/` | Мягкое удаление аккаунта |

### Администратор (роль `admin`)

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/admin/roles/` | Список ролей |
| GET | `/api/admin/resources/` | Список ресурсов |
| GET | `/api/admin/actions/` | Список действий |
| GET/POST | `/api/admin/permissions/` | Просмотр / создание правил |
| DELETE | `/api/admin/permissions/<uuid>/` | Удаление правила |
| POST/DELETE | `/api/admin/user-roles/` | Назначение / снятие роли |

### Mock-бизнес-ресурсы

| Метод | URL | Требуемое право |
|-------|-----|----------------|
| GET | `/api/mock/projects/` | `projects:list` |
| GET | `/api/mock/projects/<id>/` | `projects:read` |
| GET | `/api/mock/documents/` | `documents:list` |
| GET | `/api/mock/reports/` | `reports:read` |

## Тестовые пользователи

| Email | Пароль | Роль |
|-------|--------|------|
| admin@test.local | Admin12345 | admin |
| manager@test.local | Manager12345 | manager |
| employee@test.local | Employee12345 | employee |

## Примеры запросов

### Регистрация

```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d "{\"first_name\":\"Анна\",\"last_name\":\"Тестова\",\"patronymic\":\"Андреевна\",\"email\":\"anna@test.local\",\"password\":\"SecurePass1\",\"password_confirm\":\"SecurePass1\"}"
```

### Login

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"manager@test.local\",\"password\":\"Manager12345\"}"
```

### Mock-проекты (с токеном)

```bash
curl http://127.0.0.1:8000/api/mock/projects/ \
  -H "Authorization: Bearer <access_token>"
```

### 403 — employee без права на documents

```bash
# employee@test.local / Employee12345 → 403 на /api/mock/documents/
```

## Структура проекта

```
config/           # settings, urls, exception handler
users/            # User, JWT, register/login/logout/profile
access_control/   # RBAC модели, admin API, seed_data
mock_resources/   # Mock views для демонстрации прав
```

## Отличие аутентификации и авторизации

- **Аутентификация** — «кто вы?» (JWT access-токен, проверка пароля при login).
- **Авторизация** — «что вам можно?» (проверка `role_permissions` по resource + action).
