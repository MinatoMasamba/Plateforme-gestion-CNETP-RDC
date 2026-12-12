import os
from datetime import timedelta
from pathlib import Path
from decouple import config, Csv
from celery.schedules import crontab

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-change-in-production')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='.pythonanywhere.com,localhost,127.0.0.1',
    cast=Csv()
)

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party
    'channels',
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'corsheaders',
    
    # Local apps
    'apps.core.apps.CoreConfig',
    'apps.experts.apps.ExpertsConfig',
    'apps.governance.apps.GovernanceConfig',
    'apps.norms.apps.NormsConfig',
    'apps.amendments.apps.AmendmentsConfig',
    'apps.meetings.apps.MeetingsConfig',
    'apps.payments.apps.PaymentsConfig',
    'apps.validation.apps.ValidationConfig',
    'apps.public.apps.PublicConfig',
    'apps.mobileapp.apps.MobileappConfig',
    'apps.documents.apps.DocumentsConfig',
    'apps.messaging.apps.MessagingConfig',
    'apps.ia_agent.apps.IaAgentConfig',
    'apps.email_agent.apps.EmailAgentConfig',
    'apps.dashboard.apps.DashboardConfig',
    'apps.gemini_drafts.apps.GeminiDraftsConfig',
    'apps.reporting.apps.ReportingConfig',
    'apps.appstore.apps.AppstoreConfig',
    'apps.simulation.apps.SimulationConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.core.ctc_audit.CTCAuditMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates', BASE_DIR / 'web' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.csrf',
                'apps.dashboard.context_processors.console_access',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION  = 'config.asgi.application'

REDIS_HOST = config('REDIS_HOST', default='127.0.0.1')
REDIS_PORT = config('REDIS_PORT', default=6379, cast=int)
REDIS_AVAILABLE = config('REDIS_AVAILABLE', default=True, cast=bool)

if REDIS_AVAILABLE:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [(REDIS_HOST, REDIS_PORT)],
            },
        },
    }
else:
    # Fallback sans Redis (polling HTTP suffit pour la messagerie)
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels.layers.InMemoryChannelLayer',
        },
    }

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': config('SQLITE_NAME', default=str(BASE_DIR / 'db.sqlite3')),
        # Réduit les erreurs « database is locked » en concurrence (dev).
        # WAL persiste dans le fichier ; les PRAGMA sont réappliqués à chaque
        # connexion via init_command. `transaction_mode=IMMEDIATE` évite les
        # interblocages entre transactions différées qui promeuvent leur verrou.
        # (commande ponctuelle : `python manage.py enable_sqlite_wal`)
        'OPTIONS': {
            'timeout': config('SQLITE_TIMEOUT', default=30, cast=int),
            'transaction_mode': 'IMMEDIATE',
            'init_command': (
                'PRAGMA journal_mode=WAL;'
                'PRAGMA synchronous=NORMAL;'
                'PRAGMA busy_timeout=30000;'
            ),
        },
    }
}

# Configuration PostgreSQL pilotée par l'environnement.
# Mettre DB_ENGINE=postgresql (ou DB_ENGINE=postgres) dans .env pour basculer.
# Par défaut on reste sur SQLite pour le développement.
DB_ENGINE = config('DB_ENGINE', default='sqlite').strip().lower()
if DB_ENGINE in ('postgres', 'postgresql', 'django.db.backends.postgresql'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME', default='cnetp_db'),
            'USER': config('DB_USER', default='cnetp_user'),
            'PASSWORD': config('DB_PASSWORD', default=''),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default='5432'),
            'CONN_MAX_AGE': config('DB_CONN_MAX_AGE', default=600, cast=int),
            'OPTIONS': {
                'connect_timeout': config('DB_CONNECT_TIMEOUT', default=10, cast=int),
            },
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-cd'
TIME_ZONE = 'Africa/Kinshasa'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'web' / 'static' / 'dist',
    BASE_DIR / 'templates' / 'static',
]

# WhiteNoise : sert les fichiers statiques compressés directement depuis Django,
# ce qui permet de tourner en production sans reverse-proxy Nginx.
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}
WHITENOISE_MAX_AGE = config('WHITENOISE_MAX_AGE', default=31536000, cast=int)

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'core.User'

# Console d'administration — groupe d'accès dédié (les superusers restent autorisés)
CONSOLE_ACCESS_GROUP = config('CONSOLE_ACCESS_GROUP', default='Administrateurs CNE-ITP')

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'api.v1.pagination.StandardResultsSetPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '200/day',
        'user': '2000/day',
        'mobile_auth': '5/minute',
        'meeting_join': '30/minute',
    },
}

# JWT Configuration
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'CNETP API',
    'DESCRIPTION': 'API pour la plateforme de gestion des normes CNETP',
    'VERSION': '1.0.0',
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny'],
}

# CORS Configuration — ouvert en dev (DEBUG), restreint en production.
CORS_ALLOW_ALL_ORIGINS = config('CORS_ALLOW_ALL_ORIGINS', default=DEBUG, cast=bool)
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_PRIVATE_NETWORK = True  # Chrome Private Network Access (localhost → 127.0.0.1)
CORS_ALLOWED_ORIGINS = config(
    'CORS_ALLOWED_ORIGINS',
    default=(
        'http://localhost:3000,http://localhost:5173,http://localhost:8000,'
        'http://localhost:8080,http://127.0.0.1:8080,'
        'http://localhost:8081,http://127.0.0.1:8081,'
        'http://localhost:8082,http://127.0.0.1:8082'
    ),
    cast=Csv(),
)

# Headers custom envoyés par le client Flutter mobile
from corsheaders.defaults import default_headers
CORS_ALLOW_HEADERS = list(default_headers) + [
    'x-device-id',
    'x-client-version',
]

# Security settings for production and reverse-proxy HTTPS
CSRF_TRUSTED_ORIGINS = config(
    'CSRF_TRUSTED_ORIGINS',
    default='https://workalldomain.pythonanywhere.com',
    cast=Csv()
)
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=False, cast=bool)
SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=False, cast=bool)
CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=False, cast=bool)
SESSION_COOKIE_SAMESITE = config('SESSION_COOKIE_SAMESITE', default='Lax')
SECURE_PROXY_SSL_HEADER = config(
    'SECURE_PROXY_SSL_HEADER',
    default='HTTP_X_FORWARDED_PROTO, https',
    cast=Csv(post_process=tuple),
)
SECURE_HSTS_SECONDS = config('SECURE_HSTS_SECONDS', default=0, cast=int)
SECURE_HSTS_INCLUDE_SUBDOMAINS = config('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=False, cast=bool)
SECURE_HSTS_PRELOAD = config('SECURE_HSTS_PRELOAD', default=False, cast=bool)
SECURE_CONTENT_TYPE_NOSNIFF = config('SECURE_CONTENT_TYPE_NOSNIFF', default=True, cast=bool)
SECURE_BROWSER_XSS_FILTER = config('SECURE_BROWSER_XSS_FILTER', default=True, cast=bool)
X_FRAME_OPTIONS = 'DENY'

# Cache Configuration — Redis si disponible, LocMemCache sinon
REDIS_URL = config('REDIS_URL', default='')
if REDIS_URL:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': REDIS_URL,
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'cnetp-cache',
        }
    }

# Session Configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
# SESSION_CACHE_ALIAS = 'default'

LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = 'inscription-expert/'

# URL publique de la plateforme — utilisée dans les liens d'activation/confirmation
SITE_URL = config('SITE_URL', default='http://localhost:8000')
APPSTORE_PACKAGES_ROOT = Path(config('APPSTORE_PACKAGES_ROOT', default=str(BASE_DIR / '.appstore_packages')))
CLIENT_DIAGNOSTICS_DIR = Path(config('CLIENT_DIAGNOSTICS_DIR', default=str(BASE_DIR / '.client_diagnostics')))


# Mandatement bancaire pain.001 — coordonnées du compte débiteur CNETP.
# Laisser les valeurs bancaires vides tant qu'elles ne sont pas fournies par le
# service financier : l'export est alors refusé avec un message explicite.
CNETP_SEPA_DEBTOR_NAME = config('CNETP_SEPA_DEBTOR_NAME', default='CNETP')
CNETP_SEPA_DEBTOR_IBAN = config('CNETP_SEPA_DEBTOR_IBAN', default='')
CNETP_SEPA_DEBTOR_BIC = config('CNETP_SEPA_DEBTOR_BIC', default='')
CNETP_SEPA_CURRENCY = config('CNETP_SEPA_CURRENCY', default='USD')


# Celery Configuration — actif si CELERY_BROKER_URL est défini
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default=CELERY_BROKER_URL)
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Africa/Kinshasa'
# True = exécuter les tasks en mode synchrone sans broker (utile en dev sans Redis)
CELERY_TASK_ALWAYS_EAGER = config('CELERY_TASK_ALWAYS_EAGER', default=not bool(CELERY_BROKER_URL), cast=bool)

# Tâches périodiques (Celery Beat). Nécessite un broker (Redis).
CELERY_BEAT_SCHEDULE = {
    'fermeture-sc-temporaires': {
        'task': 'apps.governance.tasks.close_expired_temporary_sc',
        'schedule': 60,
    },
    'rappels-reunions-experts': {
        'task': 'apps.meetings.tasks.send_meeting_reminders',
        'schedule': 60,
    },
    'digest-notifications-quotidien': {
        'task': 'apps.mobileapp.tasks.send_all_notification_digests',
        'schedule': 24 * 60 * 60,  # toutes les 24h
    },
    'rapport-quotidien-neuronne': {
        'task': 'apps.ia_agent.tasks.send_neuronne_daily_report',
        'schedule': crontab(hour=23, minute=55),
    },
    'relève-boite-email-agent': {
        'task': 'apps.email_agent.tasks.poll_inbox',
        'schedule': config('EMAIL_AGENT_POLL_INTERVAL', default=60, cast=int),
    },
}

# Activation explicite du pilote INEA externe après configuration des données/fournisseur.
# Phase ultérieure : aucun panneau ni endpoint INEA actif sans activation explicite.
INEA_ENABLED = False
INEA_EXTERNAL_AI_ENABLED = config('INEA_EXTERNAL_AI_ENABLED', default=False, cast=bool)

# Email Configuration
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
GDRIVE_CLIENT_ID = config('GDRIVE_CLIENT_ID', default='')
GDRIVE_CLIENT_SECRET = config('GDRIVE_CLIENT_SECRET', default='')
GDRIVE_REFRESH_TOKEN = config('GDRIVE_REFRESH_TOKEN', default='')
# Un dossier dédié CNE-ITP est obligatoire avant tout transfert.
GDRIVE_ROOT_FOLDER_ID = config('GDRIVE_ROOT_FOLDER_ID', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@cnetp.cd')

# Agent IA — DeepSeek — laisser vide pour désactiver
DEEPSEEK_API_KEY = config('DEEPSEEK_API_KEY', default='')
DEEPSEEK_MODEL = config('DEEPSEEK_MODEL', default='deepseek-chat')
DEEPSEEK_BASE_URL = config('DEEPSEEK_BASE_URL', default='https://api.deepseek.com')
DEEPSEEK_MAX_TOKENS = config('DEEPSEEK_MAX_TOKENS', default=8192, cast=int)
DEEPSEEK_TEMPERATURE = config('DEEPSEEK_TEMPERATURE', default=0.7, cast=float)
DEEPSEEK_TIMEOUT = config('DEEPSEEK_TIMEOUT', default=120, cast=int)
IA_AGENT_MAX_TOOL_ITERATIONS = config('IA_AGENT_MAX_TOOL_ITERATIONS', default=8, cast=int)

# Agent e-mail CNE-ITP — réponse automatique aux experts.
# Mode : DISABLED (aucune réponse), DRAFT (brouillons à valider), AUTO (envoi direct autorisé).
EMAIL_AGENT_MODE = config('EMAIL_AGENT_MODE', default='DISABLED')
EMAIL_AGENT_POLL_INTERVAL = config('EMAIL_AGENT_POLL_INTERVAL', default=60, cast=int)
EMAIL_AGENT_MIN_CONFIDENCE = config('EMAIL_AGENT_MIN_CONFIDENCE', default=0.55, cast=float)
# Instructions système complémentaires (base de connaissances / consignes de style).
EMAIL_AGENT_SYSTEM_PROMPT_EXTRA = config('EMAIL_AGENT_SYSTEM_PROMPT_EXTRA', default='')
# Réception IMAP — laisser EMAIL_IMAP_HOST vide pour désactiver la relève.
EMAIL_IMAP_HOST = config('EMAIL_IMAP_HOST', default='')
EMAIL_IMAP_PORT = config('EMAIL_IMAP_PORT', default=993, cast=int)
EMAIL_IMAP_USE_SSL = config('EMAIL_IMAP_USE_SSL', default=True, cast=bool)
EMAIL_IMAP_USER = config('EMAIL_IMAP_USER', default='')
EMAIL_IMAP_PASSWORD = config('EMAIL_IMAP_PASSWORD', default='')
EMAIL_IMAP_MAILBOX = config('EMAIL_IMAP_MAILBOX', default='INBOX')
# Coordonnées professionnelles du support diffusées aux experts (jamais de secrets).
SUPPORT_NAME = config('SUPPORT_NAME', default='Support technique CNE-ITP')
SUPPORT_WHATSAPP = config('SUPPORT_WHATSAPP', default='')
SUPPORT_PHONE = config('SUPPORT_PHONE', default='')
SUPPORT_EMAIL = config('SUPPORT_EMAIL', default='')
SUPPORT_HOURS = config('SUPPORT_HOURS', default='')
SUPPORT_SIGNATURE = config('SUPPORT_SIGNATURE', default='Le Secrétariat technique CNE-ITP')

# Administration Neuronne : verrouille la création console au profit de l'assistant.
NEURONNE_CONSOLE_WRITE_LOCK = config('NEURONNE_CONSOLE_WRITE_LOCK', default=True, cast=bool)
NEURONNE_REPORT_RECIPIENTS = config('NEURONNE_REPORT_RECIPIENTS', default='')

# Réunions LiveKit auto-hébergées — laisser vide pour désactiver la salle.
LIVEKIT_URL = config('LIVEKIT_URL', default='')
LIVEKIT_API_URL = config('LIVEKIT_API_URL', default='')
LIVEKIT_API_KEY = config('LIVEKIT_API_KEY', default='')
LIVEKIT_API_SECRET = config('LIVEKIT_API_SECRET', default='')
LIVEKIT_TOKEN_TTL_SECONDS = config('LIVEKIT_TOKEN_TTL_SECONDS', default=300, cast=int)
LIVEKIT_EGRESS_OUTPUT_DIR = config('LIVEKIT_EGRESS_OUTPUT_DIR', default='')
REUNION_JOIN_WINDOW_MINUTES = config('REUNION_JOIN_WINDOW_MINUTES', default=15, cast=int)
MEETING_VOTE_REQUIRE_SESSION = config('MEETING_VOTE_REQUIRE_SESSION', default=False, cast=bool)
# Fichiers audio privés, hors de MEDIA_ROOT public.
RECORDINGS_DIR = config('RECORDINGS_DIR', default='') or str(BASE_DIR / 'private' / 'recordings')
WHISPER_MODEL = config('WHISPER_MODEL', default='large-v3-turbo')
WHISPER_DEVICE = config('WHISPER_DEVICE', default='cpu')
WHISPER_COMPUTE_TYPE = config('WHISPER_COMPUTE_TYPE', default='int8')
WHISPER_LANGUAGE = config('WHISPER_LANGUAGE', default='fr')
WHISPER_BEAM_SIZE = config('WHISPER_BEAM_SIZE', default=5, cast=int)

# WhatsApp via Twilio (laisser vide pour désactiver l'envoi réel)
TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
TWILIO_WHATSAPP_FROM = config('TWILIO_WHATSAPP_FROM', default='')

# Firebase Cloud Messaging (FCM) Configuration
FIREBASE_CREDENTIALS_PATH = config('FIREBASE_CREDENTIALS_PATH', default='')
FIREBASE_CREDENTIALS_JSON = config('FIREBASE_CREDENTIALS_JSON', default='')

# Notification Settings
NOTIFICATION_SETTINGS = {
    'EMAIL_ENABLED': config('NOTIFICATION_EMAIL_ENABLED', default=True, cast=bool),
    'FCM_ENABLED': config('NOTIFICATION_FCM_ENABLED', default=True, cast=bool),
    'RETRY_ATTEMPTS': config('NOTIFICATION_RETRY_ATTEMPTS', default=3, cast=int),
    'RETRY_DELAY_SEC': config('NOTIFICATION_RETRY_DELAY_SEC', default=60, cast=int),
}

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}

# Create logs directory if it doesn't exist
os.makedirs(BASE_DIR / 'logs', exist_ok=True)
