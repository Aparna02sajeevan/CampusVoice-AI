
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import RevokedAccessToken


class RevocationAwareJWTAuthentication(JWTAuthentication):

    def get_user(self, validated_token):

        jti = validated_token.get("jti")

        if jti and RevokedAccessToken.objects.filter(jti=jti).exists():
            raise AuthenticationFailed(
                "Your session has expired. Please log in again."
            )

        return super().get_user(validated_token)
