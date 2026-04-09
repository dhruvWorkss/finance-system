import os


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance.db")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_MINUTES = 60
