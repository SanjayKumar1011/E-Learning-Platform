from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema

from .models import Course, Enrollment
from .permissions import IsInstructor, IsStudent
from .serializers import (
    CourseSerializer,
    EnrollmentSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterView(APIView):
    """Public endpoint for user self-registration."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterSerializer,
        responses={201: RegisterSerializer},
        description="Register a new user (student / instructor / admin).",
    )
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        role = request.data.get('role', 'student')

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Username already exists.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        User.objects.create_user(username=username, password=password, role=role)
        return Response(
            {'message': 'User registered successfully'},
            status=status.HTTP_201_CREATED,
        )


class UserListView(APIView):
    """List all users (any authenticated user)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response({
            "total_users": users.count(),
            "users": serializer.data,
        })


class CourseView(generics.ListCreateAPIView):
    """List or create courses. Only instructors may create."""

    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    filterset_fields = ['instructor__username']
    search_fields = ['title', 'description']
    ordering_fields = ['title']

    def get_permissions(self):
        if self.request.method == 'POST':
            self.permission_classes = [IsAuthenticated, IsInstructor]
        else:
            self.permission_classes = [AllowAny]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


class EnrollmentView(generics.ListCreateAPIView):
    """List or create enrollments. Only students may enroll."""

    serializer_class = EnrollmentSerializer
    queryset = Enrollment.objects.all()

    def get_permissions(self):
        if self.request.method == 'POST':
            self.permission_classes = [IsAuthenticated, IsStudent]
        else:
            self.permission_classes = [IsAuthenticated, IsStudent | IsInstructor]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
