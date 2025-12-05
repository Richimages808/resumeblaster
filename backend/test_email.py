import sys
import os

# Add the current directory to sys.path to make imports work
sys.path.append(os.getcwd())

from services.email_service import email_service

def test_send_email():
    to_email = "RIch@richheaton.com"
    subject = "Test Email from ShootCast Platform"
    body = "This is a test email to verify the SendGrid integration is working correctly."
    
    print(f"Attempting to send email to {to_email}...")
    
    success = email_service.send_email(to_email, subject, body)
    
    if success:
        print("✅ Email sent successfully!")
    else:
        print("❌ Failed to send email.")

if __name__ == "__main__":
    test_send_email()
