import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-dev-key-change-in-production')

DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() in ('1', 'true', 'yes')

ALLOWED_HOSTS = ['*']

# CSRF и CORS: для продакшена задайте в env реальный домен (или несколько через запятую).
# Список: CSRF_TRUSTED_ORIGINS / CORS_ALLOWED_ORIGINS. Один origin: FRONTEND_URL.
def _get_origins(list_var: str, single_var: str):
    raw = os.environ.get(list_var, '').strip()
    if raw:
        return [x.strip() for x in raw.split(',') if x.strip()]
    single = os.environ.get(single_var, '').strip()
    if single:
        return [single]
    if DEBUG:
        return ['http://localhost:5173', 'http://127.0.0.1:5173', 'http://localhost:4173', 'https://*.loca.lt']
    return []

CSRF_TRUSTED_ORIGINS = _get_origins('CSRF_TRUSTED_ORIGINS', 'FRONTEND_URL')
CORS_ALLOWED_ORIGINS = _get_origins('CORS_ALLOWED_ORIGINS', 'FRONTEND_URL')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'drf_spectacular',
    'catalog',
]

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.i18n',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# База: по умолчанию SQLite; для продакшена задайте DATABASE_URL (PostgreSQL)
if os.environ.get('DATABASE_URL'):
    import dj_database_url
    DATABASES = {'default': dj_database_url.config(conn_max_age=600)}
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Без валидаторов пароля: в админке можно задавать любой пароль (в т.ч. короткий и простой).
AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('ru', 'Русский'),
    ('uz', 'Oʻzbekcha'),
    ('en', 'English'),
]
LOCALE_PATHS = [BASE_DIR / 'catalog' / 'locale']

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_REDIRECT_URL = '/admin/'
LOGOUT_REDIRECT_URL = '/admin/login/'

# CORS: см. выше CORS_ALLOWED_ORIGINS (env: CORS_ALLOWED_ORIGINS или FRONTEND_URL).
# В продакшене задайте реальный домен; в DEBUG без env — localhost:5173.
CORS_ALLOW_CREDENTIALS = True  # куки сессии админки при кросс-доменном запросе
CORS_ALLOW_ALL_ORIGINS = False
