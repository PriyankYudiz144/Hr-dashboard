"""
Email service for sending emails.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List

from core.config import settings


class EmailService:
    """Service for sending emails."""
    
    @staticmethod
    def send_email(
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send an email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
            from_email: Sender email (defaults to settings.EMAIL_FROM)
        
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            from_email = from_email or settings.EMAIL_FROM
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_email
            msg['To'] = to_email
            
            # Add plain text part
            text_part = MIMEText(body, 'plain')
            msg.attach(text_part)
            
            # Add HTML part if provided
            if html_body:
                html_part = MIMEText(html_body, 'html')
                msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT) as server:
                server.starttls()
                server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    @staticmethod
    def send_otp_email(to_email: str, otp: str) -> bool:
        """Send OTP email for password reset."""
        subject = "Password Reset OTP"
        body = f"Your OTP for password reset is: {otp}\n\nThis OTP will expire in 10 minutes."
        html_body = f"""
        <html>
          <body>
            <h2>Password Reset OTP</h2>
            <p>Your OTP for password reset is: <strong>{otp}</strong></p>
            <p>This OTP will expire in 10 minutes.</p>
          </body>
        </html>
        """
        return EmailService.send_email(to_email, subject, body, html_body)
    
    @staticmethod
    def send_welcome_email(to_email: str, full_name: str) -> bool:
        """Send welcome email to new user."""
        subject = "Welcome to HR Dashboard"
        body = f"Welcome {full_name}!\n\nYour account has been created successfully."
        html_body = f"""
        <html>
          <body>
            <h2>Welcome to HR Dashboard</h2>
            <p>Hello {full_name},</p>
            <p>Your account has been created successfully.</p>
          </body>
        </html>
        """
        return EmailService.send_email(to_email, subject, body, html_body)


# Create a singleton instance
email_service = EmailService()

