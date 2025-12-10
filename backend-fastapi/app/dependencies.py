from fastapi import Header, HTTPException, status
from typing import Optional

# ----------------------------------------------------------------------
# Dependencia para obtener el ID del Operador (Auditoría)
# Simula la obtención del usuario logueado a través de un Header o Token.
# ----------------------------------------------------------------------

def get_current_operador(x_operador_id: Optional[str] = Header(None)) -> str:
    """
    Dependencia de FastAPI para extraer el ID del operador (usuario)
    desde el encabezado 'X-Operador-Id' de la petición.
    
    Si el header no está presente o está vacío, se asume un ID por defecto.
    En una aplicación real, esto se manejaría con JWTs y un sistema de Auth.
    """
    
    # 🚨 NOTA DE LA PAUTA: "Guardar fecha/hora y usuario/operador en operaciones clave"
    # Usamos un ID por defecto si no se envía para que las operaciones sigan funcionando
    # y no falle la inyección de dependencia.
    
    if x_operador_id:
        # Si se envía un ID, lo usamos
        return x_operador_id.strip()
    else:
        # Si no se envía, usamos un ID por defecto.
        return "OPERADOR_DEFAULT_99"