import uuid
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import HTMLResponse
from datetime import datetime

# ====================================================
# DEFINICIÓN DEL ROUTER
# ====================================================
router = APIRouter()

# ----------------------------------------------------
# Lógica de Formato
# ----------------------------------------------------
def format_clp(value: float | str) -> str:
    """Formatea un valor numérico como CLP con separador de miles."""
    try:
        # Ejemplo: 12345.67 -> "12.345,67"
        return f"${float(value):,.2f}".replace(",", "_TEMP_").replace(".", ",").replace("_TEMP_", ".")
    except (TypeError, ValueError):
        return "$0,00"

def format_kwh(value: float | str) -> str:
    """Formatea el consumo de kWh sin decimales."""
    try:
        return f"{float(value):,.0f}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"

# ----------------------------------------------------
# 💥 Función Principal de Renderizado HTML
# ----------------------------------------------------
def generate_boleta_html(boleta_data: Dict[str, Any], cliente_data: Dict[str, Any], include_download_css: bool = False) -> str:
    """
    Genera el contenido HTML para la boleta, útil para el envío por correo o descarga.
    :param include_download_css: Si es True, incluye estilos de impresión (para simular PDF).
    """
    
    total_pagar_clp = format_clp(boleta_data['total_pagar'])
    kwh_total = format_kwh(boleta_data['kwh_total'])
    
    # Manejar campos opcionales del cliente
    direccion = cliente_data.get('direccion_facturacion') or 'No especificada'
    
    # Estilos CSS
    css_base = """
        body { font-family: 'Arial', sans-serif; margin: 0; padding: 0; background-color: #f0f2f5; }
        .boleta-container { 
            background-color: #ffffff; 
            padding: 40px; 
            border-radius: 10px; 
            max-width: 700px; 
            margin: 30px auto; 
            box-shadow: 0 5px 15px rgba(0,0,0,0.1); 
            border: 1px solid #e0e0e0;
        }
        .header { text-align: center; margin-bottom: 30px; border-bottom: 3px solid #004d99; padding-bottom: 15px; }
        .header h1 { color: #004d99; margin: 0; font-size: 2em; }
        .cliente-info { margin-bottom: 25px; padding: 15px; border-radius: 5px; background-color: #f7f9fc; }
        .detalle-monto { margin-top: 20px; border: 1px solid #ccc; border-radius: 5px; }
        .detalle-monto table { width: 100%; border-collapse: collapse; }
        .detalle-monto th, .detalle-monto td { padding: 12px; text-align: left; border-bottom: 1px solid #eee; }
        .detalle-monto th { background-color: #e9ecef; font-weight: bold; }
        .total-row { background-color: #004d99; color: white; font-size: 1.2em; font-weight: bold; }
        .total-row td { padding: 15px; text-align: right !important; }
        .auditoria { font-size: 0.8em; color: #999; margin-top: 30px; border-top: 1px solid #eee; padding-top: 10px; }
    """
    
    css_print = ""
    if include_download_css:
        css_print = """
        @media print {
            .boleta-container { margin: 0; box-shadow: none; border: none; }
            /* Ocultar elementos de UI si existieran */
        }
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Boleta CGE - Mes {boleta_data['mes']}/{boleta_data['anio']}</title>
        <style>
            {css_base}
            {css_print}
        </style>
    </head>
    <body>
        <div class="boleta-container">
            <div class="header">
                <h1>BOLETA DE CONSUMO CGE</h1>
                <p>Periodo: Mes {boleta_data['mes']} / {boleta_data['anio']}</p>
            </div>
            
            <div class="cliente-info">
                <p><strong>Razón Social:</strong> {cliente_data['nombre_razon']}</p>
                <p><strong>RUT:</strong> {cliente_data['rut']}</p>
                <p><strong>Dirección:</strong> {direccion}</p>
                <p><strong>Email:</strong> {cliente_data.get('email_contacto') or 'No registrado'}</p>
                <p><strong>ID Boleta:</strong> {boleta_data['id_boleta']}</p>
            </div>

            <h2>Resumen de Consumo</h2>
            <div style="font-size: 1.2em; text-align: center; margin-bottom: 20px;">
                <strong>Consumo Total:</strong> {kwh_total} kWh
            </div>

            <h2>Detalle de Cargos</h2>
            <div class="detalle-monto">
                <table>
                    <thead>
                        <tr>
                            <th>Concepto</th>
                            <th style="text-align: right;">Monto</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Consumo de Energía ({kwh_total} kWh @ {format_clp(boleta_data['tarifa_base'] / float(boleta_data['kwh_total']))} / kWh)</td>
                            <td style="text-align: right;">{format_clp(boleta_data['tarifa_base'])}</td>
                        </tr>
                        <tr>
                            <td>Cargo Fijo de Distribución</td>
                            <td style="text-align: right;">{format_clp(boleta_data['cargos'])}</td>
                        </tr>
                        <tr style="font-weight: bold;">
                            <td>Subtotal Neto</td>
                            <td style="text-align: right;">{format_clp(boleta_data['tarifa_base'] + boleta_data['cargos'])}</td>
                        </tr>
                        <tr>
                            <td>Impuesto al Valor Agregado (IVA 19%)</td>
                            <td style="text-align: right;">{format_clp(boleta_data['iva'])}</td>
                        </tr>
                        <tr class="total-row">
                            <td>TOTAL A PAGAR</td>
                            <td style="text-align: right;">{total_pagar_clp}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            
            <div class="auditoria">
                <p>Estado de la Boleta: {boleta_data['estado']}</p>
                <p>Emitida el: {boleta_data['created_at'].strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p>Operador de Registro: {boleta_data.get('operador_id', 'N/A')}</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content

# ----------------------------------------------------
# Lógica del Service/DB (Mock para que los Endpoints funcionen)
# ----------------------------------------------------
def get_boleta_and_cliente_data(boleta_id: int) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """Simula la obtención de datos de la DB para el renderizado."""
    if boleta_id != 1 and boleta_id != 100:
        raise HTTPException(status_code=404, detail=f"Boleta con ID {boleta_id} no encontrada.")

    # Datos de ejemplo (simulan el resultado de tu lógica de negocio)
    boleta = {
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
    cliente = {
        'id_cliente': 101,
        'nombre_razon': 'Juan Pérez Limitada',
        'rut': '11.222.333-4',
        'direccion_facturacion': 'Calle Falsa 123, Santiago',
        'email_contacto': 'juan.perez@example.com'
    }
    return boleta, cliente

# ----------------------------------------------------
# 📌 ENDPOINTS (Lógica CRUD y Opciones A/B)
# ----------------------------------------------------

# 1. Opción A: Simular Envío de Correo (DEFINIDA PRIMERO: Es más específica)
@router.get("/correo/boleta/{boleta_id}")
def send_boleta_email(boleta_id: int):
    """Endpoint /correo/boleta/{id} simula el envío SMTP (Req. Cubierto)."""
    try:
        boleta_data, cliente_data = get_boleta_and_cliente_data(boleta_id)
    except HTTPException as e:
        raise e
        
    html_content = generate_boleta_html(boleta_data, cliente_data, include_download_css=False)
    
    return {
        "message": f"Simulación de envío de boleta {boleta_id} por SMTP exitosa.",
        "status": f"Enviado a {cliente_data['email_contacto']}",
        "preview_length": len(html_content)
    }

# 2. Opción B: Descargar/Imprimir Boleta (DEFINIDA EN SEGUNDO LUGAR: Es más específica)
@router.get("/descargar/{boleta_id}", response_class=HTMLResponse)
def download_boleta(boleta_id: int):
    """Endpoint /descargar/{id} genera HTML para impresión/PDF (Req. Cubierto)."""
    try:
        boleta_data, cliente_data = get_boleta_and_cliente_data(boleta_id)
    except HTTPException as e:
        raise e
        
    html_content = generate_boleta_html(boleta_data, cliente_data, include_download_css=True)
    
    return Response(
        content=html_content,
        media_type="text/html",
        # headers={"Content-Disposition": f"attachment; filename=boleta_{boleta_id}.html"} 
    )

# 3. Endpoint de CRUD (LECTURA) (DEFINIDO AL FINAL: Es la ruta más genérica)
@router.get("/{boleta_id}", response_model=Dict[str, Any], status_code=status.HTTP_200_OK)
def get_boleta(boleta_id: int):
    """Obtiene el resumen de una boleta por ID."""
    boleta_data, _ = get_boleta_and_cliente_data(boleta_id)
    return boleta_data