
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers

from .models import UserProfile


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    college = serializers.CharField(
    max_length=200,
    write_only=True
    )

    course = serializers.CharField(
    max_length=100,
    write_only=True
    )

    department = serializers.CharField(
    max_length=100,
    write_only=True
    )

    year = serializers.IntegerField(
    min_value=1,
    max_value=4,
    write_only=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'college',
            'course',
            'department',
            'year'
        ]

    def validate_username(self, value):
        if not value.upper().startswith('TLY'):
            raise serializers.ValidationError(
                "Username must start with TLY."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "Email already registered."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):

        college = validated_data.pop('college')
        course = validated_data.pop('course')
        department = validated_data.pop('department')
        year = validated_data.pop('year')

        user = User.objects.create_user(**validated_data)

        UserProfile.objects.create(
            user=user,
            college=college,
            course=course,
            department=department,
            year=year
        )


        return user
