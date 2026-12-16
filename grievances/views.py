from django.shortcuts import render

# Create your views here.
from django.db.models import Count
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from .models import Grievance, StaffProfile,Feedback,Notification
from .serializers import (GrievanceSerializer,
    GrievanceAssignmentSerializer)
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
from ai_engine.rag.answer_generator import generate_answer
from ai_engine.department import recommend_department


class GrievanceCreateView(generics.CreateAPIView):
    queryset = Grievance.objects.all()
    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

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

    def perform_create(self, serializer):
        description = serializer.validated_data.get("description", "")

        # AI category prediction
        category_result = classify_grievance(description)
        predicted_category = category_result["category"]

        # AI priority prediction
        predicted_priority = predict_priority(description)

        # Generate grievance summary
        summary = summarize_grievance(description)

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
