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
    # Fix postgresql:// uri if provided by hosting services (Render/Heroku)
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
