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
    
    # Fallback to local SQLite database if DATABASE_URL is not set
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 
        'sqlite:///' + os.path.join(backend_dir, 'database', 'slicestation.db')
    )
    # Fix database URI scheme prefixes if provided by hosting services (Render/Heroku/Railway)
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
    elif SQLALCHEMY_DATABASE_URI.startswith("mysql://") or SQLALCHEMY_DATABASE_URI.startswith("mysql+pymysql://"):
        if SQLALCHEMY_DATABASE_URI.startswith("mysql://"):
            SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("mysql://", "mysql+pymysql://", 1)
        # Remove unsupported ssl-mode query param from Aiven URLs for PyMySQL
        if "?ssl-mode=" in SQLALCHEMY_DATABASE_URI or "&ssl-mode=" in SQLALCHEMY_DATABASE_URI:
            SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("?ssl-mode=REQUIRED", "").replace("&ssl-mode=REQUIRED", "").replace("?ssl-mode=REQUIRED", "").replace("ssl-mode=REQUIRED", "")
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

