# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import get_db
from validators import calcular_distancia_haversine
from datetime import datetime

# Inicializamos FastAPI
app = FastAPI(title="Sistema de Asistencia - SENATI")

# Configuración de CORS: Permite que aplicaciones externas (como el HTML de tu cámara) se conecten
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Obtenemos la conexión a Supabase
supabase = get_db()

# Esquema de datos: Define exactamente qué datos obligatorios debe enviar el celular
class SolicitudAsistencia(BaseModel):
    user_id: str
    latitud: float
    longitud: float
    action: str  # Debe ser 'ENTRADA' o 'SALIDA'

# RUTA PRINCIPAL (ENDPOINT)
@app.post("/api/marcar-asistencia")
async def marcar_asistencia(datos: SolicitudAsistencia):
    # Validar que la acción sea correcta
    if datos.action not in ['ENTRADA', 'SALIDA']:
        raise HTTPException(status_code=400, detail="Acción inválida. Debe ser ENTRADA o SALIDA.")

    # 1. CONTROL GEOGRÁFICO: Traer la ubicación de la empresa desde Supabase
    empresa = supabase.table("asis_clients").select("*").limit(1).execute()
    if not empresa.data:
        raise HTTPException(status_code=500, detail="La empresa no está configurada en la base de datos.")
    
    config_empresa = empresa.data[0]
    
    # Calcular distancia real usando nuestro validador matemático
    distancia = calcular_distancia_haversine(
        datos.latitud, datos.longitud,
        config_empresa['latitude'], config_empresa['longitude']
    )

    # Si está fuera del rango permitido (ej. 100 metros)
    if distancia > config_empresa['allowed_radius_meters']:
        # Registramos el LOG en Supabase como DENEGADO por auditoría antes de cortar
        supabase.table("asis_attendance_logs").insert({
            "user_id": datos.user_id,
            "action": datos.action,
            "status": "DENEGADO",
            "notes": f"Fuera de rango por {round(distancia, 2)} metros."
        }).execute()
        
        raise HTTPException(status_code=403, detail="No te encuentras en tu centro de trabajo.")

    # 2. CONTROL DE SECUENCIA: No permitir Salida sin Entrada previa
    if datos.action == 'SALIDA':
        hoy = datetime.utcnow().strftime('%Y-%m-%d')
        # Buscamos si el usuario ya registró una entrada exitosa el día de hoy
        entradas_hoy = supabase.table("asis_attendance_logs")\
            .select("*")\
            .eq("user_id", datos.user_id)\
            .eq("action", "ENTRADA")\
            .eq("status", "EXITOSO")\
            .gte("timestamp", hoy)\
            .execute()
            
        if not entradas_hoy.data:
            supabase.table("asis_attendance_logs").insert({
                "user_id": datos.user_id,
                "action": datos.action,
                "status": "DENEGADO",
                "notes": "Intento de marcar SALIDA sin ENTRADA previa."
            }).execute()
            
            raise HTTPException(status_code=400, detail="No puedes marcar salida sin haber registrado tu entrada hoy.")

    # 3. REGISTRO EXITOSO: Si pasa todos los filtros, guardamos la asistencia
    resultado = supabase.table("asis_attendance_logs").insert({
        "user_id": datos.user_id,
        "action": datos.action,
        "status": "EXITOSO",
        "notes": f"Marcación correcta a {round(distancia, 2)} metros de la empresa."
    }).execute()

    return {
        "status": "OK",
        "message": f"¡Registro de {datos.action} procesado con éxito!",
        "distancia_metros": round(distancia, 2)
    }