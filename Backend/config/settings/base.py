"""Shared Django settings for all environments."""

from pathlib import Path

import dj_database_url
import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parents[2]
env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    SERVICE_BACKENDS=(str, "mentor=mock,knowledge=mock,engineering=mock"),
)
environ.Env.read_env(BASE_DIR / ".env")


def parse_service_backends(value: str) -> dict[str, str]:
    """Parse and validate the configured backend for each shared service."""
    backends = {}
    for item in value.split(","):
        name, separator, backend = item.partition("=")
        if not separator or name not in {"mentor", "knowledge", "engineering"}:
            raise ImproperlyConfigured(f"Invalid SERVICE_BACKENDS entry: {item!r}")
        if backend not in {"mock", "real", "http"}:
            raise ImproperlyConfigured(f"Invalid backend for {name}: {backend!r}")
        if name in backends:
            raise ImproperlyConfigured(f"Duplicate SERVICE_BACKENDS entry: {name!r}")
        backends[name] = backend
    expected = {"mentor", "knowledge", "engineering"}
    if set(backends) != expected:
        missing = ", ".join(sorted(expected - set(backends)))
        raise ImproperlyConfigured(
            "SERVICE_BACKENDS must configure mentor, knowledge, and engineering; "
            f"missing: {missing or 'none'}."
        )
    return backends


SECRET_KEY = env("SECRET_KEY", default="change-me")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
MAX_UPLOAD_MB = env.int("MAX_UPLOAD_MB", default=10)
MAX_UPLOAD_BYTES = env.int(
    "MAX_UPLOAD_BYTES",
    default=MAX_UPLOAD_MB * 1024 * 1024,
)

_database_url = env("DATABASE_URL", default="")
if not _database_url:
    database_fields = {
        "NAME": env("DB_NAME", default=""),
        "USER": env("DB_USER", default=""),
        "PASSWORD": env("DB_PASSWORD", default=""),
        "HOST": env("DB_HOST", default=""),
        "PORT": env("DB_PORT", default="5432"),
    }
    missing_database_fields = [
        key for key in ("NAME", "USER", "PASSWORD", "HOST") if not database_fields[key]
    ]
    if missing_database_fields:
        missing = ", ".join(f"DB_{key}" for key in missing_database_fields)
        raise ImproperlyConfigured(
            "Configure DATABASE_URL or all discrete database variables. "
            f"Missing: {missing}."
        )
    _database_config = {
        "ENGINE": "django.db.backends.postgresql",
        **database_fields,
        "CONN_MAX_AGE": env.int("DB_CONN_MAX_AGE", default=60),
    }
else:
    _database_config = dj_database_url.parse(
        _database_url,
        conn_max_age=env.int("DB_CONN_MAX_AGE", default=60),
    )
DATABASES = {"default": _database_config}
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"]["OPTIONS"] = {"sslmode": env("DB_SSLMODE", default="prefer")}

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "apps.contracts.apps.ContractsConfig",
    "apps.core.apps.CoreConfig",
    "apps.accounts.apps.AccountsConfig",
    "apps.onboarding.apps.OnboardingConfig",
    "apps.projects.apps.ProjectsConfig",
    "apps.workspace.apps.WorkspaceConfig",
    "apps.progress.apps.ProgressConfig",
    "apps.gamification.apps.GamificationConfig",
    "apps.instructor.apps.InstructorConfig",
    "apps.orchestration.apps.OrchestrationConfig",
    "apps.intelligence.apps.IntelligenceConfig",
    "apps.engineering.apps.EngineeringConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
MIDDLEWARE.insert(1, "apps.core.middleware.RequestIDMiddleware")
MIDDLEWARE.insert(
    MIDDLEWARE.index("django.contrib.auth.middleware.AuthenticationMiddleware") + 1,
    "apps.core.middleware.OnboardingGateMiddleware",
)
CSRF_FAILURE_VIEW = "apps.core.errors.csrf_failure"

ROOT_URLCONF = "config.urls"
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
    }
]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
        )
    },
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
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_ROOT = env("MEDIA_ROOT", default=BASE_DIR / "media")
MEDIA_URL = "media/"
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_BYTES

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.core.authentication.SessionAuthentication401"
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.core.errors.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "user": "300/min",
        "anon": "60/min",
        "login": "5/min",
        "register": "10/hour",
        "mentor": "30/min",
    },
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardPagination",
}

SERVICE_TOKEN = env("SERVICE_TOKEN", default="")
SEED_DEMO_PASSWORD = env(
    "SEED_DEMO_PASSWORD",
    default=env("DEMO_PASSWORD", default=""),
)
SESSION_COOKIE_SECURE = env.bool("SESSION_COOKIE_SECURE", default=False)
CSRF_COOKIE_SECURE = env.bool("CSRF_COOKIE_SECURE", default=False)
LOG_LEVEL = env("LOG_LEVEL", default="INFO").upper()
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "request_id": {
            "()": "apps.core.middleware.RequestIDLogFilter",
        }
    },
    "formatters": {
        "request": {
            "format": "%(asctime)s %(levelname)s [request_id=%(request_id)s] "
            "%(name)s: %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "filters": ["request_id"],
            "formatter": "request",
        }
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
}

_service_backends = {
    key: env(f"SERVICE_BACKENDS_{key.upper()}", default="")
    for key in ("mentor", "knowledge", "engineering")
}
if any(_service_backends.values()):
    if not all(_service_backends.values()):
        raise ImproperlyConfigured(
            "Set all SERVICE_BACKENDS_MENTOR, SERVICE_BACKENDS_KNOWLEDGE, and "
            "SERVICE_BACKENDS_ENGINEERING variables together."
        )
    _backends_value = ",".join(
        f"{key}={value}" for key, value in _service_backends.items()
    )
else:
    _backends_value = env("SERVICE_BACKENDS")
SERVICE_BACKENDS = parse_service_backends(_backends_value)

M2_GENERATION_PROVIDER = env(
    "M2_GENERATION_PROVIDER",
    default="apps.orchestration.gemini.GeminiGenerationProvider",
)
M2_EVALUATION_PROVIDER = env(
    "M2_EVALUATION_PROVIDER",
    default="apps.intelligence.evaluation.DeterministicEvaluationProvider",
)
M2_RELEASE_PROVIDER = env(
    "M2_RELEASE_PROVIDER",
    default="apps.engineering.services.EngineeringService",
)
M4_ARTIFACT_PROVIDER = env(
    "M4_ARTIFACT_PROVIDER",
    default="apps.engineering.providers.GeminiArtifactGenerationProvider",
)
M3_SEMANTIC_COSINE_THRESHOLD = env.float(
    "M3_SEMANTIC_COSINE_THRESHOLD",
    default=0.75,
)
M3_KEYWORD_SCORE_RATIO = env.float("M3_KEYWORD_SCORE_RATIO", default=0.5)
M3_CHUNK_CHARS = env.int("M3_CHUNK_CHARS", default=1800)
M3_CHUNK_OVERLAP_CHARS = env.int("M3_CHUNK_OVERLAP_CHARS", default=180)
COMMIT_SHA = env("COMMIT_SHA", default="unknown")

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

SPECTACULAR_SETTINGS = {
    "TITLE": "ArchAI API",
    "DESCRIPTION": "Member 1 platform and learner experience API.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
