from django.urls import path

from .views import AdminLoginView, AdminProfileView, AdminTokenRefreshView, ChangePasswordView

urlpatterns = [
    path("login/", AdminLoginView.as_view(), name="admin-login"),
    path("refresh/", AdminTokenRefreshView.as_view(), name="admin-token-refresh"),
    path("profile/", AdminProfileView.as_view(), name="admin-profile"),
    path("change-password/", ChangePasswordView.as_view(), name="admin-change-password"),
]
