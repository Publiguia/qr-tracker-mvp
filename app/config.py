import os
SECRET_KEY = os.getenv("SECRET_KEY", "changeme-super-secret-key")
BASE_DOMAIN = os.getenv("BASE_DOMAIN", "http://localhost:8000")
WHATSAPP_URL = os.getenv("WHATSAPP_URL", "https://wa.me/5492616295789")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app.db")
