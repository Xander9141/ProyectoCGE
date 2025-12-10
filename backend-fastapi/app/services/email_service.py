import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, Any

from app.config import settings
from app.services.boleta_render_service import generate_boleta_html # 💥 IMPORTACIÓN CLAVE

def send_boleta_email(boleta_data: Dict[str, Any], cliente_data: Dict[str, Any]):
    """Envía la boleta como contenido HTML en un correo electrónico."""
    
    # Usamos .get para manejar si el email_contacto es None
    if not cliente_data.get('email_contacto'):
        raise ValueError("El cliente no tiene un email de contacto registrado.")

    receiver_email = cliente_data['email_contacto']
    
    # 1. Crear el mensaje
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"Tu Boleta CGE - Mes {boleta_data['mes']}/{boleta_data['anio']}"
    msg['From'] = settings.SENDER_EMAIL
    msg['To'] = receiver_email
    
    # 2. Generar el contenido HTML (Usando el nuevo servicio, sin CSS de descarga)
    # 🚨 NOTA: Se pasa include_download_css=False ya que es un correo, no una descarga.
    html_body = generate_boleta_html(boleta_data, cliente_data, include_download_css=False)
    
    # 3. Adjuntar el HTML
    part = MIMEText(html_body, 'html')
    msg.attach(part)
    
    # 4. Conexión y Envío (Usando SMTP)
    try:
        # Se usa el protocolo TLS para seguridad
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls() 
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SENDER_EMAIL, receiver_email, msg.as_string())
            
        print(f"Correo enviado exitosamente a {receiver_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("Error de autenticación SMTP. Revisa usuario y contraseña.")
        # Propagar la excepción para que FastAPI la capture
        raise
    except Exception as e:
        print(f"Error al enviar correo: {e}")
        # Propagar la excepción para que FastAPI la capture
        raise