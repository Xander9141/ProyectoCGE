# app/services/boleta_render_service.py

from typing import Dict, Any
from fastapi import HTTPException
from datetime import datetime

# NOTA: Este servicio contiene la lógica de MOCK de la base de datos.
# Deberías reemplazar 'get_full_boleta_data' con llamadas a tu ORM (SQLAlchemy) real.

class BoletaRenderService:
    """
    Servicio encargado de obtener todos los datos de la boleta y del cliente 
    necesarios para el renderizado HTML, simulación de correo o descarga.
    """

    def __init__(self):
        # En una aplicación real, aquí se inyectaría la dependencia de la DB
        pass 

    def get_full_boleta_data(self, boleta_id: int) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Simula la obtención de datos de la Boleta y del Cliente asociados desde la DB.
        
        :param boleta_id: ID de la boleta a buscar.
        :return: Una tupla con (datos_boleta, datos_cliente).
        :raises HTTPException 404: Si la boleta o el cliente no se encuentran.
        """
        
        # --- Datos Mock para Pruebas (REEMPLAZAR con lógica DB real) ---
        if boleta_id not in [1, 100]:
            raise HTTPException(status_code=404, detail=f"Boleta con ID {boleta_id} no encontrada.")
            
        # Si la boleta existe (mock)
        datos_boleta = {
            'id_boleta': boleta_id,
            'cliente_id': 101,
            'mes': 10,
            'anio': 2025,
            'kwh_total': 543.5,
            'tarifa_base': 58700.0,
            'cargos': 3500.0,
            'iva': 11818.0, 
            'total_pagar': 74018.0,
            'estado': 'Pagada',
            'created_at': datetime.now(),
            'operador_id': 50
        }
        
        datos_cliente = {
            'id_cliente': 101,
            'nombre_razon': 'Juan Pérez Limitada',
            'rut': '11.222.333-4',
            'direccion_facturacion': 'Calle Falsa 123, Santiago',
            'email_contacto': 'juan.perez@example.com'
        }
        # --------------------------------------------------------
        
        return datos_boleta, datos_cliente