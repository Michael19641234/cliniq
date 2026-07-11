from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.models import User
from apps.accounts.permissions import IsAdmin
from apps.accounts.serializers import (
    ClinIQTokenObtainPairSerializer,
    PatientRegistrationSerializer,
    StaffCreateSerializer,
    UserSerializer,
)


class LoginView(TokenObtainPairView):
    serializer_class = ClinIQTokenObtainPairSerializer


class PatientRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PatientRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class StaffListCreateView(generics.ListCreateAPIView):
    """Admin-only: create/list DOCTOR and NURSE accounts."""

    queryset = User.objects.filter(role__in=[User.Role.DOCTOR, User.Role.NURSE]).order_by("full_name")
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        return StaffCreateSerializer if self.request.method == "POST" else UserSerializer


class DoctorListView(generics.ListAPIView):
    """Any authenticated user can see the doctor roster -- used by patients
    picking a doctor to book an appointment with."""

    queryset = User.objects.filter(role=User.Role.DOCTOR).order_by("full_name")
    serializer_class = UserSerializer
