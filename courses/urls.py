from django.urls import path
from .views import RegisterView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import CourseView, EnrollmentView, UserListView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('courses/', CourseView.as_view(), name='courses'),
    path('enrollments/', EnrollmentView.as_view(), name='enrollments'),
    path('users/', UserListView.as_view(), name='user-list'),  # New endpoint for user list
]
