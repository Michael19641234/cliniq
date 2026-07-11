"""
Django settings for ClinIQ (CDSS) backend.

Every configurable value is read from the environment so the exact same
image/codebase runs against SQLite locally and Postgres+Redis in Docker.
"""
import json
import os
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def env(key, default=None):
    return os.environ.get(key, default)


def env_bool(key, default=False):
    val = os.environ.get(key)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def env_list(key, default=""):
    val = os.environ.get(key, default)
    return [item.strip() for item in val.split(",") if item.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY", "insecure-dev-only-secret-key")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,192.168.0.183")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "apps.accounts",
    "apps.patients",
    "apps.clinical",
    "apps.inference",
    "apps.notifications",
    "apps.appointments",
    "apps.pharmacies",
    "apps.payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

WSGI_APPLICATION = "config.wsgi.application"

# --- Database -----------------------------------------------------------
# DATABASE_URL unset -> local SQLite (no Docker/Postgres required for dev).
# DATABASE_URL set (docker-compose) -> Postgres 15.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

AUTH_USER_MODEL = "accounts.User"

# bcrypt (cost factor 12, Django's default `rounds`) is tried first for new
# hashes; PBKDF2 stays listed so Django's own test fixtures/tooling keep working.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- REST framework / JWT ------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_FILTER_BACKENDS": (),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=int(env("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", "15"))
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=int(env("JWT_REFRESH_TOKEN_LIFETIME_DAYS", "1"))
    ),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}

# --- CORS -----------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list(
    "DJANGO_CORS_ALLOWED_ORIGINS",
    # http://localhost is the origin Capacitor's Android WebView uses for the
    # packaged app (see cdss-frontend/capacitor.config.json's androidScheme
    # -- set to "http", not "https", because the backend itself is served
    # over plain HTTP on the LAN for local demos, and an HTTPS app origin
    # calling an HTTP API trips Chromium's Mixed Content blocking).
    "http://localhost:3000,http://localhost:5173,http://localhost,https://localhost",
)

# --- Internal services ------------------------------------------------
# Note: local (non-Docker) dev defaults to 8002, not 8001 -- port 8001 gets
# stuck in a permanently-listening state on this machine after a process is
# killed (confirmed via WMI: no owning process exists, yet the OS keeps the
# socket marked in-use). Docker Compose is unaffected -- it sets
# FASTAPI_ML_URL explicitly to http://fastapi-ml:8001 on the container network.
FASTAPI_ML_URL = env("FASTAPI_ML_URL", "http://localhost:8002")
FASTAPI_ML_TIMEOUT_SECONDS = float(env("FASTAPI_ML_TIMEOUT_SECONDS", "10"))
REDIS_URL = env("REDIS_URL", "redis://localhost:6379/0")

# Web Push (PWA notifications) -- self-generated VAPID keypair, no
# third-party account. Empty by default so push silently no-ops; polling
# in ChatBox.jsx remains the reliable delivery path either way.
VAPID_PUBLIC_KEY = env("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = env("VAPID_PRIVATE_KEY", "")
VAPID_CONTACT_EMAIL = env("VAPID_CONTACT_EMAIL", "admin@cliniq.test")

_DEFAULT_CRITICAL_LAB_THRESHOLDS = {
    "potassium": {"low": 2.5, "high": 6.5},
    "glucose": {"low": 40, "high": 400},
    "sodium": {"low": 120, "high": 160},
    "creatinine": {"high": 5.0},
    "wbc": {"low": 1.0, "high": 30.0},
    "spo2": {"low": 88},
}
try:
    CRITICAL_LAB_THRESHOLDS = json.loads(env("CRITICAL_LAB_THRESHOLDS_JSON", "")) or _DEFAULT_CRITICAL_LAB_THRESHOLDS
except json.JSONDecodeError:
    CRITICAL_LAB_THRESHOLDS = _DEFAULT_CRITICAL_LAB_THRESHOLDS
