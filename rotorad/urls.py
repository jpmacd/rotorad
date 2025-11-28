from django.contrib import admin
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import path, include, re_path
from django.views.generic.base import RedirectView
from .settings import PROJECT_NAME
from rotorad.pages.views import disabled
from allauth.account.views import LoginView, LogoutView
from allauth.socialaccount.providers.microsoft.views import (
    oauth2_login,
    oauth2_callback,
)

urlpatterns = [
    # path("admin/", admin.site.urls),
    # ALLAUTH ENABLE ROUTES
    path("", RedirectView.as_view(url="/auth/login/", permanent=True), name="root"),
    path(
        "favicon.ico",
        RedirectView.as_view(url=staticfiles_storage.url("favicon.ico")),
    ),
    path("auth/login/", LoginView.as_view(), name="account_login"),
    path("auth/logout/", LogoutView.as_view(), name="account_logout"),
    path("auth/signup/", LogoutView.as_view(), name="account_signup"),
    path("auth/microsoft/login/", oauth2_login, name="microsoft_login"),
    path("auth/microsoft/login/callback/", oauth2_callback, name="microsoft_callback"),
    # ALLAUTH DISABLE ROUTES
    re_path(r"^auth/.+", disabled),
    # CUSTOM ROUTES
    path("pages/", include(f"{PROJECT_NAME}.pages.urls")),
]
