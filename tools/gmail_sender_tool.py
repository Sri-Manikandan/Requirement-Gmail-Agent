import json
import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from langchain_core.tools import tool
from tools.gmail_auth import get_gmail_service
from email_template import format_email_body, get_email_subject


def send_analysis_email(analysis: dict, original_subject: str) -> str:
    """Build and send the formatted analysis email via Gmail API."""
    service = get_gmail_service()

    sender = os.getenv("SENDER_EMAIL")
    recipient = os.getenv("RECIPIENT_EMAIL")
    subject = get_email_subject(original_subject)
    plain, html = format_email_body(analysis, original_subject)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()

    return f"Email sent successfully to {recipient} with subject: {subject}"


@tool
def gmail_sender_tool(payload: str) -> str:
    """Sends a formatted requirement analysis email to the internal team. Input must be a JSON string with keys: 'analysis' (dict with 5 sections) and 'original_subject' (string)."""
    data = json.loads(payload)
    return send_analysis_email(data["analysis"], data["original_subject"])
