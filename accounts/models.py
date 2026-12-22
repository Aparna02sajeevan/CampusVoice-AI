from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    college = models.CharField(max_length=200)
    course = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    year = models.IntegerField()

    def __str__(self):
        return self.user.username


class RevokedAccessToken(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='revoked_access_tokens'
    )

    jti = models.CharField(
        max_length=255,
        unique=True
    )

    expires_at = models.DateTimeField()

    revoked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Revoked token for {self.user.username}"
