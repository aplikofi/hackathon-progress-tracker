import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()


def _normalize_database_url(raw_db_url):
    """Normalize DATABASE_URL to use psycopg2 explicitly and fall back to SQLite."""
    if not raw_db_url:
        return 'sqlite:///hackathons.db'

    cleaned_url = raw_db_url.strip()
    if not cleaned_url or '[YOUR-PASSWORD]' in cleaned_url:
        return 'sqlite:///hackathons.db'

    # SQLAlchemy 2.1+ defaults bare postgresql:// URLs to psycopg (v3), whereas
    # requirements.txt installs psycopg2-binary. Explicitly select +psycopg2.
    lowered_url = cleaned_url.lower()
    for prefix in ('postgres://', 'postgresql://', 'postgresql+psycopg://'):
        if lowered_url.startswith(prefix):
            return 'postgresql+psycopg2://' + cleaned_url[len(prefix):]

    return cleaned_url


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'hackathon-tracker-secret-key')
    
    # Session Expiration & Management (Strict 2-hour lifetime)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_REFRESH_EACH_REQUEST = True
    
    # Strict Multi-User Authentication Credentials from AUTH_USERS
    raw_auth = os.environ.get('AUTH_USERS', '')
    ALLOWED_USERS = {}
    if raw_auth:
        for item in raw_auth.split(','):
            if ':' in item:
                user, pwd = item.split(':', 1)
                if user.strip() and pwd.strip():
                    ALLOWED_USERS[user.strip().lower()] = pwd.strip()
    
    # Database configuration with explicit +psycopg2 driver normalization
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.environ.get('DATABASE_URL'))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # SQLAlchemy Engine Pool Settings (Crucial for Supabase connection poolers)
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # Supabase credentials
    SUPABASE_URL = os.environ.get('SUPABASE_URL')
    SUPABASE_KEY = os.environ.get('SUPABASE_KEY')
    SUPABASE_BUCKET = os.environ.get('SUPABASE_BUCKET', 'attachments')
    
    # Supabase participated events bucket (separate from main attachments bucket)
    SUPABASE_PARTICIPATED_BUCKET = os.environ.get('SUPABASE_PARTICIPATED_BUCKET', '')
    
    # Local fallback file config
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    PARTICIPATED_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads', 'participated')
    ALLOWED_EXTENSIONS = {'md', 'pdf'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
