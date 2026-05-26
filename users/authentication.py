from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from users.tokens import TokenError, get_user_from_access_token


class BearerTokenAuthentication(BaseAuthentication):
    """Идентификация пользователя по JWT access-токену в заголовке Authorization."""

    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None

        token = parts[1]
        try:
            user = get_user_from_access_token(token)
        except TokenError as exc:
            raise AuthenticationFailed(str(exc)) from exc

        return (user, token)

    def authenticate_header(self, request):
        return self.keyword
