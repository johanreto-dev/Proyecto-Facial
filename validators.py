# validators.py
import math

def calcular_distancia_haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula la distancia exacta en metros entre dos coordenadas geográficas
    (Latitud/Longitud) utilizando la fórmula de Haversine.
    """
    # Radio de la Tierra en metros
    R = 6371000.0

    # Convertir grados a radianes
    rad_lat1 = math.radians(lat1)
    rad_lon1 = math.radians(lon1)
    rad_lat2 = math.radians(lat2)
    rad_lon2 = math.radians(lon2)

    # Diferencia de coordenadas
    dlat = rad_lat2 - rad_lat1
    dlon = rad_lon2 - rad_lon1

    # Aplicación de la fórmula matemática
    a = math.sin(dlat / 2)**2 + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distancia_metros = R * c
    return distancia_metros