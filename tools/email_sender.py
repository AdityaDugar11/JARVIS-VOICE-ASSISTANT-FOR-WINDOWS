"""
JARVIS GOAT — Phase 6: Email Sender
Send emails via Gmail SMTP with app password.
Auto-composes professional emails based on user intent.
"""

import asyncio
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors


# ── Gmail Configuration ──────────────────────────────────────
GMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD", "")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


class EmailSender:
    """Send emails via Gmail SMTP."""

    @staticmethod
    @handle_errors(user_message="Email bhejne mein problem, Boss.")
    async def send_email(
        to_email: str,
        subject: str,
        body: str,
        sender_name: str = "Aditya Dugar",
    ) -> str:
        """
        Send an email via Gmail.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body text
            sender_name: Your name for the "From" field
        """
        if not to_email or "@" not in to_email:
            return "Valid email address do, Boss."

        logger.info(f"Sending email to: {to_email} | Subject: {subject}")

        try:
            # Create email
            msg = MIMEMultipart()
            msg["From"] = f"{sender_name} <{GMAIL_ADDRESS}>"
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain", "utf-8"))

            # Send via SMTP
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: EmailSender._smtp_send(msg, to_email)
            )

            if result:
                logger.info(f"Email sent successfully to {to_email}")
                return f"Email bhej diya {to_email} ko, Boss! Subject: {subject}"
            else:
                return "Email bhejne mein problem aayi, Boss."

        except Exception as e:
            logger.error(f"Email error: {e}")
            return f"Email error: {str(e)}"

    @staticmethod
    def _smtp_send(msg, to_email: str) -> bool:
        """Send email via SMTP (blocking — runs in executor)."""
        try:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
                server.send_message(msg)
            return True
        except smtplib.SMTPAuthenticationError:
            logger.error("Gmail authentication failed. Check app password.")
            return False
        except Exception as e:
            logger.error(f"SMTP error: {e}")
            return False

    @staticmethod
    @handle_errors(user_message="Email compose karne mein problem, Boss.")
    async def compose_and_send(
        to_email: str,
        purpose: str,
        details: str = "",
        recipient_name: str = "",
        sender_name: str = "Aditya Dugar",
        email_type: str = "general",
    ) -> str:
        """
        Auto-compose and send a professional email.
        
        Args:
            to_email: Recipient email
            purpose: What the email is about (e.g., "leave application for tomorrow")
            details: Additional details (e.g., "reason: not feeling well")
            recipient_name: Name of person receiving (e.g., "Sir/Ma'am")
            sender_name: Your name
            email_type: "leave", "formal", "casual", "complaint", "general"
        """
        subject, body = EmailSender._compose_email(
            purpose, details, recipient_name, sender_name, email_type
        )

        return await EmailSender.send_email(to_email, subject, body, sender_name)

    @staticmethod
    def _compose_email(
        purpose: str,
        details: str,
        recipient_name: str,
        sender_name: str,
        email_type: str,
    ) -> tuple:
        """Generate professional email subject and body."""
        recipient = recipient_name or "Sir/Ma'am"

        if email_type == "leave" or "leave" in purpose.lower():
            subject = f"Leave Application - {sender_name}"
            body = f"""Respected {recipient},

I hope this email finds you well.

I am writing to inform you that I will not be able to attend tomorrow due to {details or 'personal reasons'}.

I kindly request you to grant me leave for the same. I will make sure to complete any pending work at the earliest.

Thank you for your understanding.

Regards,
{sender_name}
{GMAIL_ADDRESS}"""

        elif email_type == "complaint" or "complaint" in purpose.lower():
            subject = f"Complaint: {purpose}"
            body = f"""Dear {recipient},

I am writing to bring to your attention the following concern:

{purpose}

{details or ''}

I would appreciate if this matter could be looked into and resolved at the earliest.

Thank you for your time.

Regards,
{sender_name}
{GMAIL_ADDRESS}"""

        elif email_type == "casual" or "casual" in purpose.lower():
            subject = purpose
            body = f"""Hi {recipient},

{purpose}

{details or ''}

Thanks,
{sender_name}"""

        else:
            # General/formal email
            subject = purpose
            body = f"""Dear {recipient},

{purpose}

{details or ''}

Please let me know if you need any further information.

Best Regards,
{sender_name}
{GMAIL_ADDRESS}"""

        return subject, body
