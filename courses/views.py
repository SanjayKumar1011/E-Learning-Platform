from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated,AllowAny
from .permissions import IsAdmin, IsInstructor, IsStudent
from .serializers import RegisterSerializer
from drf_spectacular.utils import extend_schema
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
