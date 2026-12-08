
"""Envío de notificaciones por correo electrónico."""

import os
import smtplib
import ssl
import logging
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent / ".env")

logger = logging.getLogger(__name__)


def enviar_correo(asunto: str, cuerpo: str) -> bool:
    """Envía una notificación mediante SMTP seguro."""

    try:
        usuario = os.environ["SMTP_USER"]
        password = os.environ["SMTP_PASSWORD"]
        destino = os.environ["EMAIL_DESTINO"]
        host = os.environ["SMTP_HOST"]
        puerto = int(os.environ["SMTP_PORT"])

        mensaje = EmailMessage()
        mensaje["Subject"] = asunto
        mensaje["From"] = usuario
        mensaje["To"] = destino
        mensaje.set_content(cuerpo)

        contexto = ssl.create_default_context()

        with smtplib.SMTP(host, puerto, timeout=30) as servidor:
            servidor.ehlo()
            servidor.starttls(context=contexto)
            servidor.ehlo()
            servidor.login(usuario, password)
            servidor.send_message(mensaje)

        logger.info("Correo enviado correctamente")
        return True

    except (smtplib.SMTPException, OSError, KeyError, ValueError) as error:
        logger.error(
            "No se pudo enviar el correo: %s", error
        )
        return False
