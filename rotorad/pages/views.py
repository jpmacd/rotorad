from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, HttpResponseNotFound
from django.contrib.auth.decorators import login_required
from rotorad.pages.models import RadCheck, RotationTracker
from rotorad.healthcheck import healthcheck_db


@login_required
def disabled(request: HttpResponse) -> HttpResponse:
    return HttpResponseNotFound("404")


def healthcheck(request: HttpResponse) -> HttpResponse:
    return HttpResponseNotFound("404")


@login_required
def profile(request: HttpRequest) -> HttpResponse:
    if not healthcheck_db(alias="freeradius"):
        return render(
            request,
            "error.html",
        )
    else:
        username = request.user.username
        record = (
            RadCheck.objects.using("freeradius")
            .filter(username=username, attribute="Cleartext-Password")
            .first()
        )
        password = record.value if record else ""
        last_rotation = RotationTracker.last_rotation()

        return render(
            request,
            "profile.html",
            {
                "username": username,
                "password": password,
                "last_rotation": last_rotation,
            },
        )
