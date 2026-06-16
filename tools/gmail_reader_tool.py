import json
import base64
from langchain_core.tools import tool
from tools.gmail_auth import get_gmail_service


def _decode_body(data: str) -> str:
    return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")


def _extract_body(payload: dict) -> str:
    """Recursively extract plain-text body from email payload."""
    if "parts" in payload:
        for part in payload["parts"]:
            if part.get("mimeType") == "text/plain":
                return _decode_body(part["body"].get("data", ""))
        for part in payload["parts"]:
            result = _extract_body(part)
            if result:
                return result
    elif payload.get("mimeType") == "text/plain":
        return _decode_body(payload["body"].get("data", ""))
    return ""


def fetch_latest_unread_email() -> dict | None:
    """Fetch the latest unread email from Gmail inbox. Returns None if inbox is empty."""
    service = get_gmail_service()

    result = service.users().messages().list(
        userId="me", q="is:unread in:inbox", maxResults=1
    ).execute()

    messages = result.get("messages", [])
    if not messages:
        return None

    msg_id = messages[0]["id"]
    message = service.users().messages().get(
        userId="me", id=msg_id, format="full"
    ).execute()

    headers = {h["name"]: h["value"] for h in message["payload"]["headers"]}
    body = _extract_body(message["payload"])

    return {
        "subject": headers.get("Subject", "No Subject"),
        "from": headers.get("From", "Unknown"),
        "body": body,
    }


@tool
def gmail_reader_tool(dummy: str) -> str:
    """Fetches the latest unread email from the Gmail inbox. Returns a JSON string with subject, from, and body. Pass empty string as input."""
    email = fetch_latest_unread_email()
    if email is None:
        return json.dumps({"error": "No unread emails found in inbox"})
    return json.dumps(email)
