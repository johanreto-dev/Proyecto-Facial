# config.py
import os
from dotenv import load_dotenv

# Cargar las variables desde el archivo .env
load_dotenv()

class Settings:
    SUPABASE_URL: str = os.getenv("SUPABASE_URL")
    SUPABASE_ANON_KEY: str = os.getenv("SUPABASE_ANON_KEY")

    # Validación rápida para asegurarnos de que no estén vacías
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise ValueError("Faltan configurar las credenciales de Supabase en el archivo .env")

settings = Settings()