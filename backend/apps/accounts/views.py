from django.contrib.auth import update_session_auth_hash
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import AdminLoginSerializer, AdminProfileSerializer, ChangePasswordSerializer


@extend_schema(tags=["Auth"], summary="Admin Login (obtain JWT access & refresh token)")
class AdminLoginView(TokenObtainPairView):
    """POST username & password -> returns JWT access + refresh token."""

    permission_classes = [AllowAny]
    serializer_class = AdminLoginSerializer


@extend_schema(tags=["Auth"], summary="Refresh JWT access token")
class AdminTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


@extend_schema(tags=["Auth"], summary="Get logged-in Admin profile")
class AdminProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = AdminProfileSerializer(request.user)
        return Response(serializer.data)


@extend_schema(tags=["Auth"], summary="Change Admin password")
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"detail": "Old password is incorrect."}, status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save(using="default")
        update_session_auth_hash(request, user)
        return Response({"detail": "Password updated successfully."})
