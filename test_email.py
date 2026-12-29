import os
import smtplib
from email.message import EmailMessage

EMAIL = "simonepolinari@yahoo.it"
PASSWORD = os.environ["YAHOO_APP_PASSWORD"]

messaggio = EmailMessage()
messaggio["From"] = EMAIL
messaggio["To"] = EMAIL
messaggio["Subject"] = "TEST - Monitor comunicati SGS Lazio"

messaggio.set_content(
    "Ciao Simone!\n\n"
    "Questa è una email di prova inviata automaticamente "
    "da GitHub Actions tramite Yahoo.\n\n"
    "Se la ricevi, il sistema di notifica funziona.\n\n"
    "Monitor comunicati SGS Lazio"
)

with smtplib.SMTP_SSL(
    "smtp.mail.yahoo.com", 465, timeout=30
) as server:
    server.login(EMAIL, PASSWORD)
    server.send_message(messaggio)

print("Email di prova inviata correttamente.")
