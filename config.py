import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
# Load env variables from the .env file in this directory
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'default-secret-key-change-in-production'
    
    # Database configurations (defaults to instance/securepass.db)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'securepass.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Fernet encryption key for vault passwords
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
    if not ENCRYPTION_KEY:
        # Throw runtime error to ensure secure practices are followed
        raise RuntimeError("CRITICAL: ENCRYPTION_KEY environment variable is not set in .env")
