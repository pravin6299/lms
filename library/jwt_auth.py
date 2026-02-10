from typing import TYPE_CHECKING

from rest_framework_simplejwt.tokens import RefreshToken

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractBaseUser

__all__ = ['get_tokens_for_user']


def get_tokens_for_user(user: 'AbstractBaseUser') -> dict[str, str]:
    """Return access and refresh JWT tokens for the given user."""
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }
