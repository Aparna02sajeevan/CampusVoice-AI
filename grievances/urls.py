
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from .views import (
    GrievanceCreateView,
    MyGrievancesView,
    GrievanceDetailView,
    AdminGrievanceListView,
    AdminGrievanceStatusUpdateView,
    AdminGrievanceFilterView,
    AdminAssignGrievanceView,
    AdminCreateStaffView,
    AdminStaffListView,
    StaffAssignedGrievancesView,
    StaffGrievanceStatusUpdateView,
    AdminDashboardStatsView,
    StudentFeedbackCreateView,
    StudentFeedbackListView,
    NotificationListView,
    NotificationMarkReadView,
    NotificationMarkAllReadView,
    NotificationCountView,
    CampusChatbotView,
    LogoutView,

)

urlpatterns = [
    path('create/', GrievanceCreateView.as_view(), name='grievance-create'),
    path('my/', MyGrievancesView.as_view(), name='my-grievances'),
    path('<int:pk>/', GrievanceDetailView.as_view(), name='grievance-detail'),
    path('admin/all/', AdminGrievanceListView.as_view(), name='admin-grievances'),
path(
    'admin/update/<int:pk>/',
    AdminGrievanceStatusUpdateView.as_view(),
    name='admin-grievance-update'
),
path(
    'admin/filter/',
    AdminGrievanceFilterView.as_view(),
    name='admin-grievance-filter'
),
path(
    'admin/assign/<int:pk>/',
    AdminAssignGrievanceView.as_view(),
    name='admin-assign-grievance'
),
path(
    'admin/staff/create/',
    AdminCreateStaffView.as_view(),
    name='admin-create-staff'
),
path(
    'admin/staff/',
    AdminStaffListView.as_view(),
    name='admin-staff-list'
),
path(
    'staff/my-assignments/',
    StaffAssignedGrievancesView.as_view(),
    name='staff-assigned-grievances'
),
path(
    'staff/update/<int:pk>/',
    StaffGrievanceStatusUpdateView.as_view(),
    name='staff_update_grievance'
),
path(
    'admin/dashboard/stats/',
    AdminDashboardStatsView.as_view(),
    name='admin_dashboard_stats'
),
path(
    'feedback/create/',
    StudentFeedbackCreateView.as_view(),
    name='create_feedback'
),
path(
    'feedback/my/',
    StudentFeedbackListView.as_view(),
    name='my_feedback'
),

path(
    'notifications/my/',
    NotificationListView.as_view(),
    name='my_notifications'
),

path(
    'notifications/<int:pk>/read/',
    NotificationMarkReadView.as_view(),
    name='mark_notification_read'
),

path(
    'notifications/mark-all-read/',
    NotificationMarkAllReadView.as_view(),
    name='mark_all_notifications_read'
),
path(
    'notifications/count/',
    NotificationCountView.as_view(),
    name='notification_count'
),
path(
    'chatbot/',
    CampusChatbotView.as_view(),
    name='campus_chatbot'
),
path('logout/', LogoutView.as_view(), name='logout'),

]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
