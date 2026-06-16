import json
import os
from anthropic import Anthropic
from langchain_core.tools import tool
from prompt import SYSTEM_PROMPT


def _strip_json(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1])
    return raw.strip()


def analyze_requirements(email_body: str) -> dict:
    """Send email body to Claude and return structured analysis dict."""
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def _call():
        msg = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"Analyze this client requirement email:\n\n{email_body}"}
            ],
        )
        return json.loads(_strip_json(msg.content[0].text))

    try:
        return _call()
    except json.JSONDecodeError:
        return _call()


@tool
def claude_analyzer_tool(email_body: str) -> str:
    """Analyzes a client requirement email body using Claude AI. Returns a JSON string with functional_requirements, non_functional_requirements, risks, assumptions, and questions_to_client."""
    analysis = analyze_requirements(email_body)
    return json.dumps(analysis)
