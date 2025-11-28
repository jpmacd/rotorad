from pathlib import Path
from os import getenv
from dotenv import load_dotenv, find_dotenv
from django.db.backends.signals import connection_created

load_dotenv(find_dotenv())
PROJECT_NAME = "rotorad"
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = getenv("SECRET_KEY")
SESSION_COOKIE_SECURE = True

DEBUG = getenv("DEBUG", "True") == "True"

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "[::1]",
]

MESSAGE_STORAGE = "django.contrib.messages.storage.fallback.FallbackStorage"

LOGIN_URL = "/auth/login/"
LOGIN_REDIRECT_URL = "/pages/profile/"
LOGOUT_REDIRECT_URL = "/auth/login/"
SITE_ID = 1
STATICFILES_DIRS = [BASE_DIR / "static"]

# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
]

INSTALLED_APPS += [
    "django_extensions",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.microsoft",
    "rotorad",
    "rotorad.pages",
]


MIDDLEWARE = [
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = f"{PROJECT_NAME}.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = f"{PROJECT_NAME}.wsgi.application"


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": f"{getenv('DB_NAME')}",
        "USER": f"{getenv('DB_USER')}",
        "PASSWORD": f"{getenv('DB_PASSWORD')}",
        "HOST": f"{getenv('DB_HOST')}",
        "PORT": f"{getenv('DB_PORT')}",
    },
    "freeradius": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": f"{getenv('DB_NAME')}",
        "USER": f"{getenv('DB_USER')}",
        "PASSWORD": f"{getenv('DB_PASSWORD')}",
        "HOST": f"{getenv('DB_HOST')}",
        "PORT": f"{getenv('DB_PORT')}",
    },
}


# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

STATIC_URL = "/static/"

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

SOCIALACCOUNT_PROVIDERS = {
    "microsoft": {
        "APP": {
            "client_id": f"{getenv('SSO_CLIENT_ID')}",
            "secret": f"{getenv('SSO_CLIENT_SECRET')}",
            "settings": {
                "tenant": f"{getenv('SSO_TENANT_ID')}",
                "login_url": f"{getenv('SSO_LOGIN_URL')}",
            },
        },
        "AUTH_PARAMS": {"scope": "openid email profile User.Read"},
    }
}

# ACCOUNT_LOGOUT_REDIRECT_URL = "home"

# https://django-allauth.readthedocs.io/en/latest/configuration.html
ACCOUNT_SESSION_REMEMBER = False
ACCOUNT_SIGNUP_PASSWORD_ENTER_TWICE = False
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_SIGNUP_REDIRECT_URL = "/auth/login/"
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_LOGIN_ON_GET = True
ACCOUNT_LOGOUT_ON_GET = True
ACCOUNT_PASSWORD_RESET_ENABLED = False
SOCIALACCOUNT_EMAIL_REQUIRED = True
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_LOGIN_ON_GET = True
SOCIALACCOUNT_ONLY = getenv("SOCIALACCOUNT_ONLY", False)
SOCIALACCOUNT_STORE_TOKENS = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{levelname}] {asctime} {name}: {message}",
            "style": "{",
        },
        "simple": {"format": "[{levelname}] {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
        "file_django": {
            "class": "logging.FileHandler",
            "filename": f"{getenv('LOG_DIR', '.')}/django.log",
            "formatter": "simple",
        },
        "allauth": {
            "class": "logging.FileHandler",
            "filename": f"{getenv('LOG_DIR', '.')}/allauth.log",
            "formatter": "simple",
        },
        "file_rotorad": {
            "class": "logging.FileHandler",
            "filename": f"{getenv('LOG_DIR', '.')}/rotorad.log",
            "formatter": "verbose",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file_django"],
            "level": "INFO",
            "propagate": False,
        },
        "allauth": {
            "handlers": ["file_django"],
            "level": "INFO",
            "propagate": False,
        },
        "rotorad": {
            "handlers": ["file_rotorad"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
