import os
import logging
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)

def send_ticket_email(to_email: str, ticket_id: str, summary: str):

    missing = [ name for name, val in [("SMTP_HOST",SMTP_HOST),("SMTP_PORT",SMTP_PORT),("SMTP_USER",SMTP_USER),("SMTP_PASS",SMTP_PASS),("FROM_EMAIL",FROM_EMAIL)] if val is None]
    if missing:
        logger.error(f"Missing required environment variables: {', '.join(missing)}")
        return
    msg = EmailMessage()
    msg["Subject"] = f"Ticket {ticket_id} created"
    msg["From"] = FROM_EMAIL
    msg["To"] = to_email
    msg.set_content(
        f"Hello,\n\nYour ticket has been created.\n\nTicket ID: {ticket_id}\nSummary: {summary}\n\nThank you."
    )


    try:
 
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:
        logger.error("SMTP auth failed for %s: %s", SMTP_USER, e)
        raise RuntimeError(
            "SMTP authentication failed. If using Gmail/Outlook, you need an app "
            "password, not your normal account password."
        ) from e
    except (smtplib.SMTPException, OSError) as e:
        logger.error("Failed to send ticket email to %s: %s", to_email, e)
        raise RuntimeError(f"Failed to send email: {e}") from e
