"""
Notification service for sending emails and SMS.
Handles user notifications via SendGrid.
"""

from typing import Optional, List
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from backend.config import config
from backend.core.exceptions import ExternalServiceError

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending notifications."""
    
    @staticmethod
    def send_email(
        to_email: str,
        subject: str,
        html_content: str,
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via SendGrid.
        
        Args:
            to_email: Recipient email address.
            subject: Email subject.
            html_content: HTML email content.
            from_email: Sender email (defaults to config).
        
        Returns:
            bool: True if sent successfully.
        
        Raises:
            ExternalServiceError: If SendGrid fails.
        """
        try:
            message = Mail(
                from_email=from_email or config.FROM_EMAIL,
                to_emails=to_email,
                subject=subject,
                html_content=html_content
            )
            
            sg = SendGridAPIClient(config.SENDGRID_API_KEY)
            response = sg.send(message)
            
            logger.info(f"Email sent to {to_email}: {subject}")
            
            return response.status_code == 202
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            raise ExternalServiceError("SendGrid", str(e))
    
    @staticmethod
    def send_booking_notification(
        to_email: str,
        booking_id: str,
        booking_details: dict
    ) -> bool:
        """
        Send booking notification email.
        
        Args:
            to_email: Recipient email.
            booking_id: Booking ID.
            booking_details: Booking information.
        
        Returns:
            bool: True if sent successfully.
        """
        subject = f"New Booking Request - {booking_id}"
        
        html_content = f"""
        <h2>New Booking Request</h2>
        <p>You have received a new booking request!</p>
        
        <h3>Booking Details:</h3>
        <ul>
            <li><strong>Booking ID:</strong> {booking_id}</li>
            <li><strong>Shoot Date:</strong> {booking_details.get('shoot_date')}</li>
            <li><strong>Location:</strong> {booking_details.get('location', {}).get('address')}</li>
            <li><strong>Budget:</strong> ${booking_details.get('budget', {}).get('total')}</li>
        </ul>
        
        <p>Please log in to your account to review and respond to this booking request.</p>
        
        <p>Best regards,<br>The Talent Booking Team</p>
        """
        
        return NotificationService.send_email(to_email, subject, html_content)
    
    @staticmethod
    def send_approval_notification(
        to_email: str,
        approved: bool,
        user_type: str = "talent"
    ) -> bool:
        """
        Send approval/rejection notification.
        
        Args:
            to_email: Recipient email.
            approved: Whether approved or rejected.
            user_type: Type of user (talent, client).
        
        Returns:
            bool: True if sent successfully.
        """
        if approved:
            subject = f"Your {user_type.title()} Application Has Been Approved!"
            html_content = f"""
            <h2>Congratulations!</h2>
            <p>Your {user_type} application has been approved.</p>
            <p>You can now start {'accepting bookings' if user_type == 'talent' else 'creating bookings'}!</p>
            <p>Log in to your account to get started.</p>
            <p>Best regards,<br>The Talent Booking Team</p>
            """
        else:
            subject = f"Update on Your {user_type.title()} Application"
            html_content = f"""
            <h2>Application Update</h2>
            <p>Thank you for your interest in joining our platform.</p>
            <p>Unfortunately, we are unable to approve your {user_type} application at this time.</p>
            <p>If you have questions, please contact our support team.</p>
            <p>Best regards,<br>The Talent Booking Team</p>
            """
        
        return NotificationService.send_email(to_email, subject, html_content)
    
    @staticmethod
    def send_payment_notification(
        to_email: str,
        amount: float,
        payment_type: str
    ) -> bool:
        """
        Send payment notification.
        
        Args:
            to_email: Recipient email.
            amount: Payment amount.
            payment_type: Type of payment.
        
        Returns:
            bool: True if sent successfully.
        """
        subject = f"Payment {payment_type.title()} - ${amount}"
        
        html_content = f"""
        <h2>Payment Confirmation</h2>
        <p>A payment of <strong>${amount}</strong> has been processed.</p>
        <p><strong>Payment Type:</strong> {payment_type.replace('_', ' ').title()}</p>
        <p>You can view the details in your account dashboard.</p>
        <p>Best regards,<br>The Talent Booking Team</p>
        """
        
        return NotificationService.send_email(to_email, subject, html_content)
    @staticmethod
    def send_application_received_notification(
        to_email: str,
        name: str
    ) -> bool:
        """
        Send application received notification.
        
        Args:
            to_email: Recipient email.
            name: Applicant name.
        
        Returns:
            bool: True if sent successfully.
        """
        subject = "We've Received Your Application!"
        
        html_content = f"""
        <h2>Application Received</h2>
        <p>Hi {name},</p>
        <p>Thanks for applying to join our platform! We have received your application and portfolio.</p>
        <p>Our team is currently reviewing your images and details. We will email you again shortly once the approval process has been completed.</p>
        <p>Best regards,<br>The Talent Booking Team</p>
        """
        
        return NotificationService.send_email(to_email, subject, html_content)
