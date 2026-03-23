from pydantic_settings import BaseSettings
from pydantic import EmailStr

class Settings(BaseSettings):
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    from_email: EmailStr
    
    class Config:
        env_file = ".env"

settings = Settings()