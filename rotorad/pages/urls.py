from django.urls import path

from . import views

urlpatterns = [
    path("disabled/", views.disabled, name="pages_disabled"),
    path("profile/", views.profile, name="pages_profile"),
]
