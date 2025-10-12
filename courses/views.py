from rest_framework import status,generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated,AllowAny
from .permissions import IsAdmin, IsInstructor, IsStudent
from .serializers import RegisterSerializer
from drf_spectacular.utils import extend_schema
from .serializers import CourseSerializer, EnrollmentSerializer, UserSerializer
from .models import Course, Enrollment, User
User = get_user_model()

# ---------------------------
# User Registration View
# ---------------------------
class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterSerializer,  # 👈 this tells Swagger what the input looks like
        responses={201: RegisterSerializer},
        description="Register a new user (Admin/Instructor only)"
    )

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        role = request.data.get('role', 'student')

        if not username or not password:
            return Response({'error': 'Username and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, password=password, role=role)
        return Response({'message': 'User registered successfully'}, status=status.HTTP_201_CREATED)

class UserListView(APIView):
    permission_classes = [IsAuthenticated]  # or [IsAdmin] if you want only admins

    def get(self, request):
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        data = {
            "total_users": users.count(),
            "users": serializer.data
        }
        return Response(data)

# class CourseView(APIView):
#     permission_classes = [IsAuthenticated, IsInstructor]

#     @extend_schema(
#         request=CourseSerializer,  # 👈 this tells Swagger what the input looks like
#         responses={201: CourseSerializer},
#         description="Create a new course (Instructor only)"
#     )

#     def post(self, request):
#         serializer = CourseSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save(instructor=request.user)
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#     def get(self, request):
#         courses = Course.objects.all()
#         serializer = CourseSerializer(courses, many=True)
#         return Response(serializer.data)
    
# class EnrollmentView(APIView):
#     permission_classes = [IsAuthenticated, IsStudent,IsInstructor]

#     @extend_schema(
#         request=EnrollmentSerializer,  # 👈 this tells Swagger what the input looks like
#         responses={201: EnrollmentSerializer},
#         description="Enroll in a course (Student only)"
#     )

#     def post(self, request):
#         serializer=EnrollmentSerializer(data=request.data)
#         if serializer.is_valid():       
#             serializer.save(student=request.user)
#             return Response(serializer.data, status=status.HTTP_201_CREATED)    
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        

#     def get(self, request):
#         enrollments = Enrollment.objects.filter(student=request.user)
#         serializer = EnrollmentSerializer(enrollments, many=True)
#         return Response(serializer.data)

class CourseView(generics.ListCreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    filterset_fields = ['instructor__username']  # Filter by instructor
    search_fields = ['title', 'description']      # Search by course name or desc
    ordering_fields = ['title']  # Order by title or price

    def get_permissions(self):
        if self.request.method == 'POST':
            self.permission_classes = [IsAuthenticated, IsInstructor]
        else:
            self.permission_classes = [AllowAny]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

class EnrollmentView(generics.ListCreateAPIView):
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