import logging
from django.dispatch import receiver
from allauth.account.signals import user_logged_in
from rotorad.pages.models import RadCheck
from django.http import HttpRequest
from rotorad.password import generate_password
from rotorad.healthcheck import healthcheck_db

logger = logging.getLogger("rotorad")


def ensure_freeradius_user(username):
    try:
        if (
            not RadCheck.objects.using("freeradius")
            .filter(username=username)
            .filter(attribute="Cleartext-Password")
            .exists()
        ):
            RadCheck.objects.using("freeradius").create(
                username=username,
                attribute="Cleartext-Password",
                op=":=",
                value=f"{generate_password()}",
            )
            logger.info(f"Created FreeRADIUS user: {username}")
        else:
            logger.info(f"FreeRADIUS user already exists: {username}")
    except Exception as e:
        logger.error(f"{e}")


@receiver(user_logged_in)
def ensure_freeradius_user_on_login(user, **kwargs):
    logger.info(f"user_logged_in triggered for {user.username}")
    if healthcheck_db(alias="freeradius"):
        ensure_freeradius_user(user.username)
    else:
        logger.error(f"Remote Database 'freeradius' is unavailable")
