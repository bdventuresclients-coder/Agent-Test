"""Send email via SMTP."""
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from app.services.email.crypto import decrypt_password


def send_smtp(
    smtp_host: str,
    smtp_port: int,
    username: str,
    password_enc: str,
    from_address: str,
    from_name: str | None,
    to_address: str,
    subject: str,
    body_html: str,
    reply_to: str | None = None,
    message_id: str | None = None,
) -> None:
    password = decrypt_password(password_enc)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    from_field = f"{from_name} <{from_address}>" if from_name else from_address
    msg["From"] = from_field
    msg["To"] = to_address
    if reply_to:
        msg["Reply-To"] = reply_to
    if message_id:
        msg["Message-ID"] = message_id

    msg.attach(MIMEText(body_html, "html"))

    context = ssl.create_default_context()
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
            server.login(username, password)
            server.sendmail(from_address, to_address, msg.as_string())
    else:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls(context=context)
            server.login(username, password)
            server.sendmail(from_address, to_address, msg.as_string())
