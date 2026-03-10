"""
Email Service for CaptureMoments
Handles sending email notifications for registrations, bookings, and reviews
"""

from flask_mail import Mail, Message
from flask import render_template_string
import os

mail = Mail()

def init_mail(app):
    """Initialize Flask-Mail with app configuration"""
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', True)
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME', '')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD', '')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@capturemoments.com')
    mail.init_app(app)

def send_registration_email(user_email, full_name):
    """Send welcome email to new user"""
    try:
        subject = "Welcome to CaptureMoments!"
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px;">
                    <h2 style="color: #d4a574;">Welcome to CaptureMoments!</h2>
                    <p>Hi {full_name},</p>
                    <p>Thank you for registering with CaptureMoments. We're excited to help you connect with professional photographers.</p>
                    <p><strong>What's next?</strong></p>
                    <ul>
                        <li><a href="https://capturemoments.com/dashboard" style="color: #d4a574;">Browse photographers</a></li>
                        <li>View their portfolios and specializations</li>
                        <li>Book your first photo session today!</li>
                    </ul>
                    <p style="color: #999; font-size: 12px; margin-top: 30px;">
                        If you didn't create this account, please ignore this email.
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg = Message(
            subject=subject,
            recipients=[user_email],
            html=html_body
        )
        mail.send(msg)
        print(f"✓ Registration email sent to {user_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send registration email: {str(e)}")
        return False

def send_booking_confirmation(client_email, client_name, photographer_name, event_date, booking_id, event_type):
    """Send booking confirmation email to client"""
    try:
        subject = f"Booking Confirmed - {photographer_name}"
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px;">
                    <h2 style="color: #d4a574;">Booking Confirmation</h2>
                    <p>Hi {client_name},</p>
                    <p>Your booking request has been submitted successfully!</p>
                    
                    <div style="background-color: #f9f9f9; padding: 15px; border-left: 4px solid #d4a574; margin: 20px 0;">
                        <h3 style="color: #333; margin-top: 0;">Booking Details</h3>
                        <p><strong>Booking ID:</strong> {booking_id[:8]}</p>
                        <p><strong>Photographer:</strong> {photographer_name}</p>
                        <p><strong>Event Type:</strong> {event_type}</p>
                        <p><strong>Event Date:</strong> {event_date}</p>
                        <p><strong>Status:</strong> <span style="color: #ff9800; font-weight: bold;">Pending</span></p>
                    </div>
                    
                    <p>The photographer will review your booking request and confirm within 24 hours. You'll receive an email notification once they respond.</p>
                    
                    <p><a href="https://capturemoments.com/my-bookings" style="background-color: #d4a574; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; display: inline-block;">View My Bookings</a></p>
                    
                    <p style="color: #999; font-size: 12px; margin-top: 30px;">
                        Questions? Contact our support team at support@capturemoments.com
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg = Message(
            subject=subject,
            recipients=[client_email],
            html=html_body
        )
        mail.send(msg)
        print(f"✓ Booking confirmation email sent to {client_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send booking confirmation email: {str(e)}")
        return False

def send_booking_status_update(client_email, client_name, photographer_name, new_status, booking_id):
    """Send booking status update email to client"""
    try:
        status_colors = {
            'Confirmed': '#4caf50',
            'Cancelled': '#f44336',
            'Completed': '#2196f3'
        }
        
        status_color = status_colors.get(new_status, '#ff9800')
        
        subject = f"Booking {new_status} - {photographer_name}"
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px;">
                    <h2 style="color: #d4a574;">Booking Update</h2>
                    <p>Hi {client_name},</p>
                    <p>Your booking has been updated:</p>
                    
                    <div style="background-color: #f9f9f9; padding: 20px; border-left: 4px solid {status_color}; margin: 20px 0; text-align: center;">
                        <h3 style="color: {status_color}; margin: 0; font-size: 24px;">{new_status.upper()}</h3>
                        <p style="color: #666; margin: 10px 0 0 0;">Booking ID: {booking_id[:8]}</p>
                    </div>
                    
                    <p><strong>Photographer:</strong> {photographer_name}</p>
                    
                    {'<p style="color: #f44336;"><strong>Note:</strong> If you need to reschedule or cancel, please <a href="https://capturemoments.com/my-bookings">view your bookings</a> for options.</p>' if new_status == 'Cancelled' else ''}
                    
                    {'<p style="color: #4caf50;"><strong>Great news!</strong> Your photographer confirmed your booking. Check your email for additional details and preparation tips.</p>' if new_status == 'Confirmed' else ''}
                    
                    <p><a href="https://capturemoments.com/my-bookings" style="background-color: #d4a574; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; display: inline-block;">View Details</a></p>
                    
                    <p style="color: #999; font-size: 12px; margin-top: 30px;">
                        Questions? Contact support@capturemoments.com
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg = Message(
            subject=subject,
            recipients=[client_email],
            html=html_body
        )
        mail.send(msg)
        print(f"✓ Booking status update email sent to {client_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send booking status email: {str(e)}")
        return False

def send_review_notification(photographer_email, reviewer_name, rating, review_text):
    """Send review notification to photographer"""
    try:
        subject = f"New {rating}-Star Review from {reviewer_name}"
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px;">
                    <h2 style="color: #d4a574;">New Review Received!</h2>
                    <p>You received a new review:</p>
                    
                    <div style="background-color: #f9f9f9; padding: 15px; border-radius: 4px; margin: 20px 0;">
                        <p><strong>{reviewer_name}</strong> left a <strong>{"⭐" * rating}</strong> review:</p>
                        <p style="font-style: italic; color: #666;">"{review_text}"</p>
                    </div>
                    
                    <p>Thank you for providing excellent service! This review helps other clients discover your work.</p>
                    
                    <p><a href="https://capturemoments.com/photographer-profile" style="background-color: #d4a574; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; display: inline-block;">View Profile</a></p>
                    
                    <p style="color: #999; font-size: 12px; margin-top: 30px;">
                        For support, contact us at support@capturemoments.com
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg = Message(
            subject=subject,
            recipients=[photographer_email],
            html=html_body
        )
        mail.send(msg)
        print(f"✓ Review notification email sent to {photographer_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send review notification email: {str(e)}")
        return False
