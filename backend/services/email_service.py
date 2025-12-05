import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.config import Config
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

class EmailService:
    def __init__(self):
        # SMTP Config
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        
        # SendGrid Config
        self.sendgrid_api_key = os.getenv('SENDGRID_API_KEY')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@shootcast.ai')

    def send_email(self, to_email, subject, body):
        # 1. Try SendGrid first if configured
        if self.sendgrid_api_key:
            return self.send_email_sendgrid(to_email, subject, body)
            
        # 2. Fallback to SMTP if configured
        if self.smtp_user and self.smtp_password:
            return self.send_email_smtp(to_email, subject, body)

        # 3. Mock Email (Development)
        print("\n" + "="*50)
        print(f"📧 MOCK EMAIL SERVICE")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print("-" * 20)
        print(body)
        print("="*50 + "\n")
        return True

    def send_email_sendgrid(self, to_email, subject, body):
        try:
            message = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=subject,
                plain_text_content=body)
            sg = SendGridAPIClient(self.sendgrid_api_key)
            response = sg.send(message)
            return response.status_code in [200, 201, 202]
        except Exception as e:
            print(f"SendGrid Error: {e}")
            return False

    def send_email_smtp(self, to_email, subject, body):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            text = msg.as_string()
            server.sendmail(self.from_email, to_email, text)
            server.quit()
            return True
        except Exception as e:
            print(f"SMTP Error: {e}")
            return False

    def send_verification_email(self, to_email, token):
        subject = "Verify your ShootCast Account"
        verification_link = f"{Config.FRONTEND_URL}/verify-email?token={token}"
        body = f"""
        Welcome to ShootCast!

        Please verify your email address by clicking the link below:
        {verification_link}

        If you did not request this, please ignore this email.

        Best,
        The ShootCast Team
        """
        return self.send_email(to_email, subject, body)

    def send_welcome_email(self, to_email, reset_link):
        subject = "Welcome to ShootCast - Account Approved!"
        body = f"""
        Congratulations! Your ShootCast account has been approved.

        Please set your password and log in using the link below:
        {reset_link}

        We are excited to have you on board.

        Best,
        The ShootCast Team
        """
        return self.send_email(to_email, subject, body)

email_service = EmailService()
