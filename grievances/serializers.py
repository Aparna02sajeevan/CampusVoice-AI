from django.db import transaction
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Grievance,
    GrievanceImage,
    StaffProfile,
    Feedback,
    Notification
)


class GrievanceImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = GrievanceImage
        fields = [
            'id',
            'image',
            'uploaded_at'
        ]
        read_only_fields = [
            'id',
            'uploaded_at'
        ]



class GrievanceSerializer(serializers.ModelSerializer):
    images = GrievanceImageSerializer(
    many=True,
    read_only=True
)

    class Meta:
        model = Grievance

        fields = [
            'id',
            'title',
            'description',
            'images',
            'summary',
            'category',
            'priority',
            'status',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'summary',
            'category',
            'priority',
            'status',
            'created_at',
            'updated_at'
        ]



class StaffProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = StaffProfile
        fields = [
            'id',
            'username',
            'department',
            'designation'
        ]


class GrievanceAssignmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Grievance
        fields = ['id', 'assigned_to']



class StaffCreateSerializer(serializers.ModelSerializer):

    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    staff_username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = StaffProfile
        fields = [
            'id',
            'username',
            'staff_username',
            'email',
            'password',
            'department',
            'designation'
        ]

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "Username already exists."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):

        username = validated_data.pop('username')
        email = validated_data.pop('email')
        password = validated_data.pop('password')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        staff = StaffProfile.objects.create(
            user=user,
            **validated_data
        )

        return staff

class StaffGrievanceStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grievance
        fields = ['status']

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = [
            'id',
            'grievance',
            'rating',
            'comment',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class NotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Notification
        fields = [
            'id',
            'grievance',
            'notification_type',
            'message',
            'is_read',
            'created_at'
        ]
        read_only_fields = fields
