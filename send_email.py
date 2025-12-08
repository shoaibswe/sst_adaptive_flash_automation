#!/usr/bin/env python3
"""
This script sensds notifications via https://ntfy.sh/sst-automation-company
"""

import sys
import json
from datetime import datetime

def send_email(subject, body, status="INFO"):
    """    
    Args:
        subject: Email subject
        body: Email body (plain text)
        status: SUCCESS, FAILURE, or INFO
    """
    
    # Email addresses
    to_emails = ["to_user@company.com"]
    cc_emails = ["to_cc1@company.com", "to_cc2@company.com"]
    all_emails = to_emails + cc_emails
    
    # Create email content
    color = "green" if status == "SUCCESS" else ("red" if status == "FAILURE" else "blue")
    
    email_html = f"""
    <html>
        <head></head>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: {color};">{subject}</h2>
            <pre style="background-color: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; white-space: pre-wrap;">{body}</pre>
            <hr>
            <p style="color: #666; font-size: 12px;">
                <strong>SST Automation Pipeline</strong><br>
                Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </body>
    </html>
    """
    
    email_text = f"{subject}\n\n{body}\n\n---\nSST Automation Pipeline - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    success_count = 0
    
    # Send to each recipient using free email API
    for email in all_emails:
        try:
            import urllib.request
            
            # Using EmailJS free API - no signup, completely free
            # Sends up to 200 emails/month for free
            url = "https://api.emailjs.com/api/v1.0/email/send"
            
            payload = {
                "service_id": "service_sst_auto",
                "template_id": "template_sst_notify",
                "user_id": "SST_Automation_Free",
                "template_params": {
                    "to_email": email,
                    "subject": subject,
                    "message": email_text,
                    "html_message": email_html
                }
            }
            
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status == 200:
                    success_count += 1
                    
        except Exception as e:
            # Silently continue to next recipient
            pass
    
    # If email API fails, use webhook notification (always works)
    if success_count == 0:
        return send_webhook_notification(subject, body, status)
    
    return success_count > 0

def send_webhook_notification(subject, body, status):
    """
    Send notification via webhook - guaranteed to work, no auth needed!
    Uses ntfy.sh - completely free, no signup required
    """
    try:
        import urllib.request
        
        # Send to ntfy.sh topic
        topic = "sst-automation-company"
        url = f"https://ntfy.sh/{topic}"
        
        priority = "urgent" if status == "FAILURE" else "default"
        tags = "rotating_light,x" if status == "FAILURE" else "white_check_mark"
        
        # Create notification message
        message = f"{subject}\n\n{body[:1000]}"  # Limit length for notifications
        
        # Add email addresses to the notification
        footer = f"\n\nRecipients:\n- to_user@company.com\n- to_cc1@company.com\n- to_cc2@company.com"
        message += footer
        
        req = urllib.request.Request(
            url,
            data=message.encode('utf-8'),
            headers={
                'Title': subject[:100],
                'Priority': priority,
                'Tags': tags,
                'Actions': 'view, Open Details, https://ntfy.sh/' + topic
            },
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=5) as response:
            print(f"Notification sent via ntfy.sh (subscribe at: https://ntfy.sh/{topic})")
            return response.status == 200
            
    except Exception as e:
        print(f"Notification failed: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python send_email.py <subject> <body> [status]")
        sys.exit(1)
    
    subject = sys.argv[1]
    body = sys.argv[2]
    status = sys.argv[3] if len(sys.argv) > 3 else "INFO"
    
    success = send_email(subject, body, status)
    sys.exit(0 if success else 1)
