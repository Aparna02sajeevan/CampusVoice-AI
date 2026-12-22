from django.core.files import images
from django.db.migrations import serializer
from django.shortcuts import render
from django.db import transaction
# Create your views here.
from PIL import Image, UnidentifiedImageError
from django.db.models import Count
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from datetime import datetime, timezone as dt_timezone
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from accounts.models import RevokedAccessToken
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from .models import (
    Grievance,
    GrievanceImage,
    StaffProfile,
    Feedback,
    Notification
)
from .serializers import (GrievanceSerializer,
    GrievanceAssignmentSerializer,GrievanceImageSerializer)
from rest_framework.filters import SearchFilter
from .serializers import StaffCreateSerializer
from .serializers import StaffProfileSerializer
from .serializers import StaffGrievanceStatusSerializer
from .serializers import NotificationSerializer
from .serializers import FeedbackSerializer
from ai_engine.classifier import classify_grievance
from ai_engine.priority import predict_priority
from ai_engine.duplicate_detector import find_duplicate_grievance
from ai_engine.summarizer import summarize_grievance
from ai_engine.rag.generator import generate_answer
from ai_engine.department import recommend_department
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

class GrievanceCreateView(generics.CreateAPIView):
    queryset = Grievance.objects.all()
    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        headers = self.get_success_headers(serializer.data)

        response_data = dict(serializer.data)
        response_data["duplicate_check"] = self.duplicate_result

        return Response(
            response_data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )


    @transaction.atomic
    def perform_create(self, serializer):
        description = serializer.validated_data.get("description", "")

        # Get uploaded images
        images = self.request.FILES.getlist("images")

        # Validate image count
        if len(images) > 5:
            raise ValidationError({
                "images": "You can upload a maximum of 5 images."
            })

        # Validate individual image size (5 MB maximum)
        # Validate image size and actual image content
        for image in images:
            if image.size > 5 * 1024 * 1024:
                raise ValidationError({
                "images": f"{image.name} exceeds the 5 MB limit."
            })

            try:
                img = Image.open(image)
                img.verify()
                image.seek(0)

            except (UnidentifiedImageError, OSError, ValueError):
                raise ValidationError({
                    "images": f"{image.name} is not a valid image."
        })

        # AI category prediction
        category_result = classify_grievance(description)
        predicted_category = category_result["category"]

        # AI priority prediction
        predicted_priority = predict_priority(description)

        # Generate grievance summary
        summary = summarize_grievance(description)

        # Recommend department
        recommended_department = recommend_department(
            description,
            predicted_category
        )

        # Save grievance
        grievance = serializer.save(
            student=self.request.user,
            category=predicted_category,
            priority=predicted_priority,
            summary=summary,
            recommended_department=recommended_department
        )

        # Save uploaded images
        for image in images:
            GrievanceImage.objects.create(
                grievance=grievance,
                image=image
            )

        # Check for similar existing grievances
        existing_grievances = list(
            Grievance.objects.exclude(id=grievance.id)
        )

        self.duplicate_result = find_duplicate_grievance(
            description,
            existing_grievances
        )

        # Submission notification
        Notification.objects.create(
            user=self.request.user,
            grievance=grievance,
            notification_type='submitted',
            message=(
                f"Your grievance '{grievance.title}' "
                "has been submitted successfully."
            )
        )



        # Save grievance
        grievance = serializer.save(
    student=self.request.user,
    category=predicted_category,
    priority=predicted_priority,
    summary=summary,
    recommended_department=recommended_department
)

        # Check for similar existing grievances
        existing_grievances = list(
            Grievance.objects.exclude(id=grievance.id)
        )

        self.duplicate_result = find_duplicate_grievance(
            description,
            existing_grievances
        )

        # Submission notification
        Notification.objects.create(
            user=self.request.user,
            grievance=grievance,
            notification_type='submitted',
            message=(
                f"Your grievance '{grievance.title}' "
                "has been submitted successfully."
            )
        )


class MyGrievancesView(generics.ListAPIView):

    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Grievance.objects.filter(
            student=self.request.user
        ).order_by('-created_at')

class GrievanceDetailView(generics.RetrieveAPIView):

    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Grievance.objects.filter(
            student=self.request.user
        )

class AdminGrievanceListView(generics.ListAPIView):

    queryset = Grievance.objects.all().order_by('-created_at')
    serializer_class = GrievanceSerializer
    permission_classes = [IsAdminUser]

class AdminGrievanceStatusUpdateView(generics.UpdateAPIView):

    queryset = Grievance.objects.all()
    serializer_class = GrievanceSerializer
    permission_classes = [IsAdminUser]

    http_method_names = ['patch', 'options', 'head']

    def perform_update(self, serializer):
        old_status = self.get_object().status
        grievance = serializer.save()

        if old_status != grievance.status:
            notification_type = (
                'resolved' if grievance.status == 'resolved'
                else 'status_update'
            )

            Notification.objects.create(
                user=grievance.student,
                grievance=grievance,
                notification_type=notification_type,
                message=f"Your grievance '{grievance.title}' status changed to {grievance.status}."
            )


class AdminGrievanceFilterView(generics.ListAPIView):

    serializer_class = GrievanceSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Grievance.objects.all().order_by('-created_at')

        category = self.request.query_params.get('category')
        priority = self.request.query_params.get('priority')
        status = self.request.query_params.get('status')

        if category:
            queryset = queryset.filter(category=category)

        if priority:
            queryset = queryset.filter(priority=priority)

        if status:
            queryset = queryset.filter(status=status)

        return queryset

class AdminAssignGrievanceView(generics.UpdateAPIView):

    queryset = Grievance.objects.all()
    serializer_class = GrievanceAssignmentSerializer
    permission_classes = [IsAdminUser]

    http_method_names = ['patch', 'options', 'head']

    def perform_update(self, serializer):
        grievance = serializer.save()

        Notification.objects.create(
            user=grievance.student,
            grievance=grievance,
            notification_type='assigned',
            message=f"Your grievance '{grievance.title}' has been assigned to a staff member."
        )

class AdminCreateStaffView(generics.CreateAPIView):

    serializer_class = StaffCreateSerializer
    permission_classes = [IsAdminUser]


class AdminStaffListView(generics.ListAPIView):

    queryset = StaffProfile.objects.select_related(
        'user'
    ).all()

    serializer_class = StaffProfileSerializer
    permission_classes = [IsAdminUser]


class StaffAssignedGrievancesView(generics.ListAPIView):

    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Grievance.objects.filter(
            assigned_to__user=self.request.user
        ).order_by('-created_at')



class StaffGrievanceStatusUpdateView(generics.UpdateAPIView):
    serializer_class = StaffGrievanceStatusSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['patch', 'options', 'head']

    def get_queryset(self):
        return Grievance.objects.filter(
            assigned_to__user=self.request.user
        )

    def perform_update(self, serializer):
        old_status = self.get_object().status
        grievance = serializer.save()

        if old_status != grievance.status:
            notification_type = (
                'resolved' if grievance.status == 'resolved'
                else 'status_update'
            )

            Notification.objects.create(
                user=grievance.student,
                grievance=grievance,
                notification_type=notification_type,
                message=(
                    f"Staff updated your grievance "
                    f"'{grievance.title}' to {grievance.status}."
                )
            )

class AdminDashboardStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total = Grievance.objects.count()

        status_summary = (
            Grievance.objects
            .values('status')
            .annotate(count=Count('id'))
            .order_by('status')
        )

        category_summary = (
            Grievance.objects
            .values('category')
            .annotate(count=Count('id'))
            .order_by('category')
        )

        priority_summary = (
            Grievance.objects
            .values('priority')
            .annotate(count=Count('id'))
            .order_by('priority')
        )

        return Response({
            'total_grievances': total,
            'status_summary': list(status_summary),
            'category_summary': list(category_summary),
            'priority_summary': list(priority_summary)
        })
class StudentFeedbackCreateView(generics.CreateAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        grievance_id = request.data.get('grievance')

        grievance = Grievance.objects.filter(
            id=grievance_id,
            student=request.user,
            status='resolved'
        ).first()

        if grievance is None:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({
                'grievance': 'Grievance not found, not yours, or not resolved.'
            })

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(grievance=grievance)

        return Response(serializer.data, status=201)

class StudentFeedbackListView(generics.ListAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Feedback.objects.filter(
            grievance__student=self.request.user
        ).select_related('grievance').order_by('-created_at')

class NotificationListView(generics.ListAPIView):

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).order_by('-created_at')

class NotificationMarkReadView(generics.UpdateAPIView):

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['patch', 'options', 'head']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        serializer.save(is_read=True)

class NotificationMarkAllReadView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request):
        Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(is_read=True)

        return Response({
            "message": "All notifications marked as read."
        })


class NotificationCountView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(
            user=request.user
        )

        total = notifications.count()
        unread = notifications.filter(is_read=False).count()
        read = notifications.filter(is_read=True).count()

        return Response({
            "total_notifications": total,
            "unread_notifications": unread,
            "read_notifications": read
        })



class CampusChatbotView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        question = request.data.get("question", "").strip()

        if not question:
            return Response(
                {"error": "Please enter a question."},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = generate_answer(question)

        return Response({
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"]
        })

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"error": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            refresh = RefreshToken(refresh_token)

            if str(refresh.get("user_id")) != str(request.user.id):
                return Response(
                    {"error": "Refresh token does not belong to this user."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            access_token = request.auth
            jti = access_token.get("jti")
            exp = access_token.get("exp")

            if not jti or not exp:
                return Response(
                    {"error": "Invalid access token."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            RevokedAccessToken.objects.get_or_create(
                jti=jti,
                defaults={
                    "user": request.user,
                    "expires_at": datetime.fromtimestamp(
                        int(exp),
                        tz=dt_timezone.utc
                    )
                }
            )

            refresh.blacklist()

            return Response(
                {"message": "Logout successful. Tokens revoked."},
                status=status.HTTP_200_OK
            )

        except TokenError:
            return Response(
                {"error": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST
            )
