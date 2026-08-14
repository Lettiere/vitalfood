from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(PWA_ENABLED=(bool, True), STATIC_MANIFEST=(bool, False))
environ.Env.read_env(BASE_DIR / ".env")

APP_ENV = env("APP_ENV", default="development").lower()
IS_PRODUCTION = APP_ENV == "production"
DEBUG = False if IS_PRODUCTION else True
SECRET_KEY = env("SECRET_KEY", default="vital-food-development-only")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["127.0.0.1", "localhost"])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
APP_NAME = env("APP_NAME", default="Vital Food")
APP_HOST = env("APP_HOST", default="127.0.0.1")
APP_PORT = env.int("APP_PORT", default=8700)
GOOGLE_TAG_MANAGER_ID = env("GOOGLE_TAG_MANAGER_ID", default="").strip()
PWA_ENABLED = env.bool("PWA_ENABLED", default=True)

DJANGO_APPS = ["django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "django.contrib.sitemaps"]
THIRD_PARTY_APPS = ["rest_framework", "django_filters", "crispy_forms", "crispy_bootstrap5", "django_extensions"]
LOCAL_APPS = ["apps.core.apps.CoreConfig", "apps.website.apps.WebsiteConfig", "apps.accounts.apps.AccountsConfig", "apps.dashboard.apps.DashboardConfig", "apps.customers.apps.CustomersConfig", "apps.establishments.apps.EstablishmentsConfig", "apps.leads.apps.LeadsConfig", "apps.access_control.apps.AccessControlConfig", "apps.articles.apps.ArticlesConfig"]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware", "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware", "apps.access_control.middleware.CurrentTenantMiddleware", "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True, "OPTIONS": {"context_processors": ["django.template.context_processors.request", "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages", "apps.website.context_processors.seo_defaults", "apps.website.context_processors.site_settings"]}}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
DATABASES = {"default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_MANIFEST = env.bool("STATIC_MANIFEST", default=IS_PRODUCTION)
STATICFILES_BACKEND = "whitenoise.storage.CompressedManifestStaticFilesStorage" if STATIC_MANIFEST else "whitenoise.storage.CompressedStaticFilesStorage"
STORAGES = {"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"}, "staticfiles": {"BACKEND": STATICFILES_BACKEND}}
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

LOGIN_URL = "/conta/entrar/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/"
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
REST_FRAMEWORK = {"DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"], "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"]}

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = env.bool(
    "SESSION_COOKIE_SECURE",
    default=IS_PRODUCTION,
)
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = env.bool(
    "CSRF_COOKIE_SECURE",
    default=IS_PRODUCTION,
)
SECURE_SSL_REDIRECT = env.bool(
    "SECURE_SSL_REDIRECT",
    default=IS_PRODUCTION,
)
SECURE_HSTS_SECONDS = env.int(
    "SECURE_HSTS_SECONDS",
    default=31536000 if IS_PRODUCTION else 0,
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = IS_PRODUCTION
SECURE_HSTS_PRELOAD = IS_PRODUCTION
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"

PUBLIC_BASE_URL = env("PUBLIC_BASE_URL", default="").rstrip("/")
SEO_SITE_NAME = env("SEO_SITE_NAME", default="Vital Food")
SEO_DEFAULT_DESCRIPTION = env("SEO_DEFAULT_DESCRIPTION", default="Consultoria em qualidade e seguranca alimentar para restaurantes, cafeterias e cozinhas industriais.")
SEO_DEFAULT_IMAGE = env("SEO_DEFAULT_IMAGE", default="")
SEO_TWITTER_SITE = env("SEO_TWITTER_SITE", default="")
SEO_DEFAULT_ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
