import os

# Automatically load .env if present
env_paths = [
    os.path.join(os.path.abspath(os.path.dirname(__file__)), '.env'),
    os.path.join(os.path.abspath(os.path.dirname(__file__)), 'routes', '.env')
]
for p in env_paths:
    if os.path.exists(p):
        try:
            with open(p, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        k, v = line.split('=', 1)
                        k = k.strip()
                        v = v.strip().strip('"').strip("'")
                        if k not in os.environ:
                            os.environ[k] = v
        except Exception:
            pass

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smartfarm-360-english-v2-secret')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, 'smartfarm.db')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash')

    # English Only configuration
    LANGUAGE = 'en'
    APP_NAME = 'SmartFarm 360'
    APP_TAGLINE = 'Your Smart Farming Partner – AI-Powered Agricultural Intelligence'

# Module-level exports for convenience
SECRET_KEY = Config.SECRET_KEY
BASE_DIR = Config.BASE_DIR
DATABASE_PATH = Config.DATABASE_PATH
UPLOAD_FOLDER = Config.UPLOAD_FOLDER
GEMINI_API_KEY = Config.GEMINI_API_KEY
GEMINI_MODEL = Config.GEMINI_MODEL
PORT = int(os.environ.get('PORT', 5000))
HOST = os.environ.get('HOST', '127.0.0.1')
DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
LANGUAGE = Config.LANGUAGE
APP_NAME = Config.APP_NAME
APP_TAGLINE = Config.APP_TAGLINE
