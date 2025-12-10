from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

# NOTA: Para producción, estas variables deben cargarse desde un archivo .env o del sistema.
class Settings(BaseSettings):
    # Configuración de Base de Datos
    DATABASE_URL: str = "postgresql+psycopg2://user:password@localhost:5432/cge_db"
    
    # 💥 Configuración SMTP (Para Opción A: Envío de Correo)
    # Ejemplo con un servicio de prueba si no tienes uno real.
    SMTP_SERVER: str = "smtp.mailtrap.io"  # O smtp.gmail.com, etc.
    SMTP_PORT: int = 2525                 # Puerto TLS/SSL
    SMTP_USER: str = "your_smtp_user"
    SMTP_PASSWORD: str = "your_smtp_password"
    SENDER_EMAIL: str = "no-responder@cge-app.cl"

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

# Instancia global de configuración
settings = Settings()