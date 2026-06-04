# database.py
from supabase import create_client, Client
from config import settings

# Inicializamos el cliente oficial usando la configuración segura
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)

def get_db():
    """Función para obtener el cliente de la base de datos listo para usar"""
    return supabase