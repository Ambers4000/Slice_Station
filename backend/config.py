import os
from dotenv import load_dotenv

# Automatically load environment variables from .env file
backend_dir = os.path.abspath(os.path.dirname(__file__))
root_dir = os.path.abspath(os.path.join(backend_dir, '..'))

load_dotenv(os.path.join(root_dir, '.env'))
load_dotenv(os.path.join(backend_dir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'slicestation-secret-key-super-secure-2026')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'slicestation-jwt-secret-key-2026')
    
    raw_db_url = os.environ.get('DATABASE_URL', '').strip()

    # Fallback to local SQLite if DATABASE_URL is not set or points to an expired/unreachable remote host (e.g. Aiven)
    if not raw_db_url or 'aivencloud.com' in raw_db_url or 'slicestation-mysql' in raw_db_url:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(backend_dir, 'database', 'slicestation.db')
    else:
        SQLALCHEMY_DATABASE_URI = raw_db_url
        if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
            SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
        elif SQLALCHEMY_DATABASE_URI.startswith("mysql://") or SQLALCHEMY_DATABASE_URI.startswith("mysql+pymysql://"):
            if SQLALCHEMY_DATABASE_URI.startswith("mysql://"):
                SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("mysql://", "mysql+pymysql://", 1)
            if "?ssl-mode=" in SQLALCHEMY_DATABASE_URI or "&ssl-mode=" in SQLALCHEMY_DATABASE_URI:
                SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("?ssl-mode=REQUIRED", "").replace("&ssl-mode=REQUIRED", "").replace("ssl-mode=REQUIRED", "")
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

