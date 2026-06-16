# Requirement Analyzer AI Agent — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a LangChain ReAct agent that reads the latest unread client email from Gmail, analyzes it with Claude, and sends a structured 5-section report to a fixed internal email address — all via OAuth2-authenticated Gmail API.

**Architecture:** Three LangChain `@tool` functions (GmailReaderTool, ClaudeAnalyzerTool, GmailSenderTool) registered with a `create_react_agent` + `AgentExecutor` in `main.py`. A shared `gmail_auth.py` handles OAuth2. `prompt.py` holds the Claude system prompt. `email_template.py` renders the HTML/plain-text email body.

**Tech Stack:** Python 3.11+, `langchain`, `langchain-anthropic`, `anthropic` SDK (`claude-sonnet-4-6`), `google-api-python-client`, `google-auth-oauthlib`, `python-dotenv`, `pytest`

---

## File Map

| File | Responsibility |
|---|---|
| `main.py` | LangChain ReAct agent entry point |
| `prompt.py` | Claude system prompt constant |
| `email_template.py` | Renders analysis dict → plain + HTML email body |
| `tools/__init__.py` | Empty package marker |
| `tools/gmail_auth.py` | Shared OAuth2 helper — returns authenticated Gmail service |
| `tools/gmail_reader_tool.py` | LangChain tool: fetches latest unread Gmail |
| `tools/claude_analyzer_tool.py` | LangChain tool: calls Claude, returns structured JSON |
| `tools/gmail_sender_tool.py` | LangChain tool: sends formatted email via Gmail API |
| `tests/conftest.py` | Adds project root to sys.path for imports |
| `tests/test_email_template.py` | Unit tests for email_template.py |
| `tests/test_gmail_reader_tool.py` | Unit tests for gmail_reader_tool (mocked API) |
| `tests/test_claude_analyzer_tool.py` | Unit tests for claude_analyzer_tool (mocked Anthropic) |
| `tests/test_gmail_sender_tool.py` | Unit tests for gmail_sender_tool (mocked API) |
| `sample_input/sample_requirement.txt` | Sample client requirement email body |
| `sample_output/sample_analysis.json` | Sample Claude JSON output |
| `.env` | API keys and config (gitignored) |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Ignores secrets and venv |

---

## Task 1: Project Scaffolding

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `.env` (template — fill in real values before running)
- Create: `tests/__init__.py`
- Create: `tools/__init__.py`
- Create: `sample_input/` directory
- Create: `sample_output/` directory

- [ ] **Step 1: Create requirements.txt**

```
anthropic
langchain
langchain-anthropic
google-auth
google-auth-oauthlib
google-api-python-client
python-dotenv
pytest
```

- [ ] **Step 2: Create .gitignore**

```
.env
credentials.json
token.json
__pycache__/
*.pyc
.pytest_cache/
venv/
.venv/
```

- [ ] **Step 3: Create .env (template)**

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
SENDER_EMAIL=yourgmail@gmail.com
RECIPIENT_EMAIL=internal@company.com
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json
```

- [ ] **Step 4: Create package marker files and directories**

```bash
mkdir -p tools tests sample_input sample_output
touch tools/__init__.py tests/__init__.py
```

- [ ] **Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: All packages install without error.

- [ ] **Step 6: Commit**

```bash
git init
git add requirements.txt .gitignore
git commit -m "chore: scaffold project with dependencies and gitignore"
```

---

## Task 2: Claude System Prompt

**Files:**
- Create: `prompt.py`

- [ ] **Step 1: Write prompt.py**

```python
SYSTEM_PROMPT = """You are a senior business analyst. A client has sent a requirement email.
Analyze it and extract the following in strict JSON format:

{
  "functional_requirements": ["list of functional requirements"],
  "non_functional_requirements": ["list of non-functional requirements"],
  "risks": ["list of potential risks"],
  "assumptions": ["list of assumptions made"],
  "questions_to_client": ["list of clarifying questions to ask"]
}

Rules:
- Be specific and actionable
- Extract only what is stated or clearly implied
- List at least 3 items per section
- Return ONLY valid JSON, no explanation, no markdown fences"""
```

- [ ] **Step 2: Verify it imports cleanly**

```bash
python -c "from prompt import SYSTEM_PROMPT; print(SYSTEM_PROMPT[:50])"
```

Expected: prints the first 50 characters of the prompt.

- [ ] **Step 3: Commit**

```bash
git add prompt.py
git commit -m "feat: add Claude system prompt for requirement analysis"
```

---

## Task 3: Email Template

**Files:**
- Create: `email_template.py`
- Create: `tests/test_email_template.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_email_template.py
import pytest
from email_template import format_email_body, get_email_subject

SAMPLE_ANALYSIS = {
    "functional_requirements": ["User login", "Dashboard view", "Export to PDF"],
    "non_functional_requirements": ["99.9% uptime", "< 2s load time", "Mobile responsive"],
    "risks": ["Data migration risk", "Third-party API dependency", "Timeline pressure"],
    "assumptions": ["Client uses Chrome", "Data stored in MySQL", "Admin access provided"],
    "questions_to_client": ["What is the expected user count?", "Is SSO required?", "What are the SLA terms?"]
}

def test_get_email_subject():
    assert get_email_subject("Build a CRM") == "RE: Requirements Analysis — Build a CRM"

def test_plain_contains_all_section_headers():
    plain, _ = format_email_body(SAMPLE_ANALYSIS, "Build a CRM")
    assert "FUNCTIONAL REQUIREMENTS" in plain
    assert "NON-FUNCTIONAL REQUIREMENTS" in plain
    assert "RISKS" in plain
    assert "ASSUMPTIONS" in plain
    assert "QUESTIONS TO CLIENT" in plain

def test_plain_contains_items():
    plain, _ = format_email_body(SAMPLE_ANALYSIS, "Build a CRM")
    assert "User login" in plain
    assert "99.9% uptime" in plain
    assert "Data migration risk" in plain

def test_html_contains_list_tags():
    _, html = format_email_body(SAMPLE_ANALYSIS, "Build a CRM")
    assert "<ol>" in html
    assert "<li>" in html
    assert "Functional Requirements" in html

def test_html_contains_all_items():
    _, html = format_email_body(SAMPLE_ANALYSIS, "Build a CRM")
    assert "Is SSO required?" in html
    assert "Client uses Chrome" in html
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
pytest tests/test_email_template.py -v
```

Expected: `ImportError` — `email_template` not found.

- [ ] **Step 3: Write email_template.py**

```python
# email_template.py

def get_email_subject(original_subject: str) -> str:
    return f"RE: Requirements Analysis — {original_subject}"


def format_email_body(analysis: dict, original_subject: str) -> tuple:
    """Returns (plain_text, html) tuple."""

    def numbered_list(items):
        return "\n".join(f"  {i+1}. {item}" for i, item in enumerate(items))

    def html_list(items):
        return "".join(f"<li>{item}</li>" for item in items)

    plain = f"""Requirements Analysis: {original_subject}

FUNCTIONAL REQUIREMENTS
{numbered_list(analysis['functional_requirements'])}

NON-FUNCTIONAL REQUIREMENTS
{numbered_list(analysis['non_functional_requirements'])}

RISKS
{numbered_list(analysis['risks'])}

ASSUMPTIONS
{numbered_list(analysis['assumptions'])}

QUESTIONS TO CLIENT
{numbered_list(analysis['questions_to_client'])}

---
Regards,
AI Requirement Analyst Bot
"""

    html = f"""<html><body>
<h2>Requirements Analysis: {original_subject}</h2>

<h3>📋 Functional Requirements</h3>
<ol>{html_list(analysis['functional_requirements'])}</ol>

<h3>⚙️ Non-Functional Requirements</h3>
<ol>{html_list(analysis['non_functional_requirements'])}</ol>

<h3>⚠️ Risks</h3>
<ol>{html_list(analysis['risks'])}</ol>

<h3>📌 Assumptions</h3>
<ol>{html_list(analysis['assumptions'])}</ol>

<h3>❓ Questions to Client</h3>
<ol>{html_list(analysis['questions_to_client'])}</ol>

<hr>
<p><em>Regards,<br>AI Requirement Analyst Bot</em></p>
</body></html>"""

    return plain, html
```

- [ ] **Step 4: Run tests to confirm they pass**

```bash
pytest tests/test_email_template.py -v
```

Expected: 5 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add email_template.py tests/test_email_template.py
git commit -m "feat: add email template formatter with tests"
```

---

## Task 4: Gmail Authentication Helper

**Files:**
- Create: `tools/gmail_auth.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Write conftest.py so pytest finds project-root imports**

```python
# tests/conftest.py
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
```

- [ ] **Step 2: Write tools/gmail_auth.py**

```python
# tools/gmail_auth.py
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]


def get_gmail_service():
    """Returns an authenticated Gmail API service object."""
    creds = _get_credentials()
    return build("gmail", "v1", credentials=creds)


def _get_credentials() -> Credentials:
    creds = None
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    creds_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as token_file:
            token_file.write(creds.to_json())

    return creds
```

- [ ] **Step 3: Verify the import works**

```bash
python -c "from tools.gmail_auth import get_gmail_service; print('OK')"
```

Expected: prints `OK` (no import errors; no OAuth flow triggered since no credentials.json yet).

- [ ] **Step 4: Commit**

```bash
git add tools/gmail_auth.py tools/__init__.py tests/conftest.py tests/__init__.py
git commit -m "feat: add Gmail OAuth2 authentication helper"
```

---

## Task 5: GmailReaderTool

**Files:**
- Create: `tools/gmail_reader_tool.py`
- Create: `tests/test_gmail_reader_tool.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_gmail_reader_tool.py
import json
import base64
import pytest
from unittest.mock import patch, MagicMock
from tools.gmail_reader_tool import fetch_latest_unread_email, gmail_reader_tool


def _make_mock_message(subject="Test Subject", sender="client@example.com", body_text="Test body"):
    encoded = base64.urlsafe_b64encode(body_text.encode()).decode()
    return {
        "payload": {
            "headers": [
                {"name": "Subject", "value": subject},
                {"name": "From", "value": sender},
            ],
            "mimeType": "text/plain",
            "body": {"data": encoded},
        }
    }


@patch("tools.gmail_reader_tool.get_gmail_service")
def test_fetch_returns_dict_with_expected_fields(mock_service):
    mock_svc = MagicMock()
    mock_service.return_value = mock_svc
    mock_svc.users().messages().list().execute.return_value = {"messages": [{"id": "abc123"}]}
    mock_svc.users().messages().get().execute.return_value = _make_mock_message()

    result = fetch_latest_unread_email()

    assert result["subject"] == "Test Subject"
    assert result["from"] == "client@example.com"
    assert result["body"] == "Test body"


@patch("tools.gmail_reader_tool.get_gmail_service")
def test_fetch_returns_none_when_inbox_empty(mock_service):
    mock_svc = MagicMock()
    mock_service.return_value = mock_svc
    mock_svc.users().messages().list().execute.return_value = {"messages": []}

    result = fetch_latest_unread_email()
    assert result is None


@patch("tools.gmail_reader_tool.fetch_latest_unread_email")
def test_tool_returns_json_string(mock_fetch):
    mock_fetch.return_value = {"subject": "S", "from": "f@f.com", "body": "B"}
    result = gmail_reader_tool.invoke({"dummy": ""})
    parsed = json.loads(result)
    assert parsed["subject"] == "S"
    assert parsed["body"] == "B"


@patch("tools.gmail_reader_tool.fetch_latest_unread_email")
def test_tool_returns_error_json_when_no_email(mock_fetch):
    mock_fetch.return_value = None
    result = gmail_reader_tool.invoke({"dummy": ""})
    parsed = json.loads(result)
    assert "error" in parsed
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
pytest tests/test_gmail_reader_tool.py -v
```

Expected: `ImportError` — `gmail_reader_tool` not found.

- [ ] **Step 3: Write tools/gmail_reader_tool.py**

```python
# tools/gmail_reader_tool.py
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
```

- [ ] **Step 4: Run tests to confirm they pass**

```bash
pytest tests/test_gmail_reader_tool.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add tools/gmail_reader_tool.py tests/test_gmail_reader_tool.py
git commit -m "feat: add GmailReaderTool with OAuth2 and tests"
```

---

## Task 6: ClaudeAnalyzerTool

**Files:**
- Create: `tools/claude_analyzer_tool.py`
- Create: `tests/test_claude_analyzer_tool.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_claude_analyzer_tool.py
import json
import pytest
from unittest.mock import patch, MagicMock
from tools.claude_analyzer_tool import analyze_requirements, claude_analyzer_tool

MOCK_ANALYSIS = {
    "functional_requirements": ["FR1", "FR2", "FR3"],
    "non_functional_requirements": ["NFR1", "NFR2", "NFR3"],
    "risks": ["Risk1", "Risk2", "Risk3"],
    "assumptions": ["A1", "A2", "A3"],
    "questions_to_client": ["Q1?", "Q2?", "Q3?"],
}


@patch("tools.claude_analyzer_tool.Anthropic")
def test_analyze_requirements_returns_dict(mock_anthropic_cls):
    mock_client = MagicMock()
    mock_anthropic_cls.return_value = mock_client
    mock_message = MagicMock()
    mock_message.content[0].text = json.dumps(MOCK_ANALYSIS)
    mock_client.messages.create.return_value = mock_message

    result = analyze_requirements("Build me a web app")

    assert isinstance(result, dict)
    assert "functional_requirements" in result
    assert "non_functional_requirements" in result
    assert "risks" in result
    assert "assumptions" in result
    assert "questions_to_client" in result


@patch("tools.claude_analyzer_tool.Anthropic")
def test_analyze_requirements_strips_markdown_fences(mock_anthropic_cls):
    mock_client = MagicMock()
    mock_anthropic_cls.return_value = mock_client
    mock_message = MagicMock()
    mock_message.content[0].text = f"```json\n{json.dumps(MOCK_ANALYSIS)}\n```"
    mock_client.messages.create.return_value = mock_message

    result = analyze_requirements("Build me a web app")
    assert result["functional_requirements"] == ["FR1", "FR2", "FR3"]


@patch("tools.claude_analyzer_tool.analyze_requirements")
def test_claude_analyzer_tool_returns_json_string(mock_analyze):
    mock_analyze.return_value = MOCK_ANALYSIS
    result = claude_analyzer_tool.invoke("Build me a web app")
    parsed = json.loads(result)
    assert parsed["risks"] == ["Risk1", "Risk2", "Risk3"]
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
pytest tests/test_claude_analyzer_tool.py -v
```

Expected: `ImportError` — `claude_analyzer_tool` not found.

- [ ] **Step 3: Write tools/claude_analyzer_tool.py**

```python
# tools/claude_analyzer_tool.py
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
```

- [ ] **Step 4: Run tests to confirm they pass**

```bash
pytest tests/test_claude_analyzer_tool.py -v
```

Expected: 3 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add tools/claude_analyzer_tool.py tests/test_claude_analyzer_tool.py
git commit -m "feat: add ClaudeAnalyzerTool with Anthropic SDK and tests"
```

---

## Task 7: GmailSenderTool

**Files:**
- Create: `tools/gmail_sender_tool.py`
- Create: `tests/test_gmail_sender_tool.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_gmail_sender_tool.py
import json
import pytest
from unittest.mock import patch, MagicMock
from tools.gmail_sender_tool import send_analysis_email, gmail_sender_tool

SAMPLE_ANALYSIS = {
    "functional_requirements": ["FR1", "FR2", "FR3"],
    "non_functional_requirements": ["NFR1", "NFR2", "NFR3"],
    "risks": ["Risk1", "Risk2", "Risk3"],
    "assumptions": ["A1", "A2", "A3"],
    "questions_to_client": ["Q1?", "Q2?", "Q3?"],
}


@patch("tools.gmail_sender_tool.get_gmail_service")
@patch.dict("os.environ", {"SENDER_EMAIL": "sender@gmail.com", "RECIPIENT_EMAIL": "team@company.com"})
def test_send_analysis_email_calls_gmail_send(mock_service):
    mock_svc = MagicMock()
    mock_service.return_value = mock_svc
    mock_svc.users().messages().send().execute.return_value = {"id": "msg123"}

    result = send_analysis_email(SAMPLE_ANALYSIS, "Build a CRM")

    assert "sent successfully" in result
    assert "team@company.com" in result
    mock_svc.users().messages().send.assert_called()


@patch("tools.gmail_sender_tool.send_analysis_email")
def test_gmail_sender_tool_parses_payload_and_calls_send(mock_send):
    mock_send.return_value = "Email sent successfully to team@company.com"
    payload = json.dumps({"analysis": SAMPLE_ANALYSIS, "original_subject": "Build a CRM"})

    result = gmail_sender_tool.invoke(payload)

    mock_send.assert_called_once_with(SAMPLE_ANALYSIS, "Build a CRM")
    assert "sent successfully" in result


@patch("tools.gmail_sender_tool.get_gmail_service")
@patch.dict("os.environ", {"SENDER_EMAIL": "s@g.com", "RECIPIENT_EMAIL": "t@c.com"})
def test_send_analysis_email_subject_is_formatted(mock_service):
    mock_svc = MagicMock()
    mock_service.return_value = mock_svc
    mock_svc.users().messages().send().execute.return_value = {"id": "x"}

    result = send_analysis_email(SAMPLE_ANALYSIS, "My Project")
    assert "RE: Requirements Analysis — My Project" in result
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
pytest tests/test_gmail_sender_tool.py -v
```

Expected: `ImportError` — `gmail_sender_tool` not found.

- [ ] **Step 3: Write tools/gmail_sender_tool.py**

```python
# tools/gmail_sender_tool.py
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
```

- [ ] **Step 4: Run tests to confirm they pass**

```bash
pytest tests/test_gmail_sender_tool.py -v
```

Expected: 3 tests PASSED.

- [ ] **Step 5: Run full test suite**

```bash
pytest tests/ -v
```

Expected: 15 tests PASSED (all 4 test files).

- [ ] **Step 6: Commit**

```bash
git add tools/gmail_sender_tool.py tests/test_gmail_sender_tool.py
git commit -m "feat: add GmailSenderTool with MIME email and tests"
```

---

## Task 8: LangChain ReAct Agent (main.py)

**Files:**
- Create: `main.py`

- [ ] **Step 1: Write main.py**

```python
# main.py
import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from tools.gmail_reader_tool import gmail_reader_tool
from tools.claude_analyzer_tool import claude_analyzer_tool
from tools.gmail_sender_tool import gmail_sender_tool

load_dotenv()

REACT_PROMPT_TEMPLATE = """You are an AI agent that processes client requirement emails.

Complete these steps in order:
1. Call gmail_reader_tool to fetch the latest unread email (pass empty string as input)
2. Extract the body field from the JSON result
3. Call claude_analyzer_tool with the email body string to get structured analysis
4. Parse the analysis JSON and build a payload JSON string with keys "analysis" and "original_subject"
5. Call gmail_sender_tool with that payload JSON string

Available tools:
{tools}

Use this exact format:
Thought: [your reasoning]
Action: [one tool name from: {tool_names}]
Action Input: [the input string for that tool]
Observation: [the tool result]
... (repeat Thought/Action/Action Input/Observation until done)
Thought: All three tools called successfully
Final Answer: Done. Requirement analysis email sent.

Begin!

Task: {input}
Thought:{agent_scratchpad}"""


def run_agent():
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
    )

    tools = [gmail_reader_tool, claude_analyzer_tool, gmail_sender_tool]
    prompt = PromptTemplate.from_template(REACT_PROMPT_TEMPLATE)
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )

    result = executor.invoke({
        "input": (
            "Process the latest unread client requirement email: "
            "read it from Gmail, analyze it with Claude, "
            "and send the analysis report to the internal team."
        )
    })

    print("\n✅ Agent finished:", result["output"])


if __name__ == "__main__":
    run_agent()
```

- [ ] **Step 2: Verify the file imports cleanly (no credentials needed yet)**

```bash
python -c "import main; print('main.py imports OK')"
```

Expected: prints `main.py imports OK`.

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: add LangChain ReAct agent orchestrating 3 Gmail+Claude tools"
```

---

## Task 9: Sample Input / Output Files

**Files:**
- Create: `sample_input/sample_requirement.txt`
- Create: `sample_output/sample_analysis.json`

- [ ] **Step 1: Write sample_input/sample_requirement.txt**

```
Subject: Web Portal Development Requirement

Hi Team,

We need a web portal for our internal HR department. Here are the key requirements:

1. Employees should be able to log in using their corporate email.
2. The portal must display leave balance, payslips, and attendance history.
3. Managers need a dashboard to approve or reject leave requests.
4. The system should send email notifications when a leave request changes status.
5. The portal should support 500 concurrent users.
6. All data must be encrypted at rest and in transit.
7. The system should be available 99.5% of the time.
8. We expect the project to be completed within 3 months.

Please review and let us know if you have any questions.

Best regards,
Sarah Johnson
Head of HR Operations
```

- [ ] **Step 2: Write sample_output/sample_analysis.json**

```json
{
  "functional_requirements": [
    "Employees can log in using corporate email credentials",
    "Portal displays leave balance, payslips, and attendance history per employee",
    "Managers can view, approve, or reject leave requests via a dedicated dashboard",
    "System sends automated email notifications on leave request status changes"
  ],
  "non_functional_requirements": [
    "System must support 500 concurrent users without degradation",
    "All data must be encrypted at rest and in transit (TLS + AES-256)",
    "System availability must meet 99.5% uptime SLA",
    "Project delivery within 3 months from kickoff"
  ],
  "risks": [
    "Corporate email integration (SSO/LDAP) may introduce authentication complexity",
    "3-month timeline is aggressive for a portal with real-time notifications and role-based access",
    "Data encryption requirements may impact query performance at scale",
    "No mention of mobile support — scope may expand after initial delivery"
  ],
  "assumptions": [
    "Authentication uses existing corporate SSO or LDAP directory",
    "Email notifications use the company's existing SMTP infrastructure",
    "Leave policy rules (types, accrual, carry-over) are already defined by HR",
    "Client will provide test data and user accounts for UAT"
  ],
  "questions_to_client": [
    "Should authentication integrate with an existing SSO provider (e.g., Okta, Azure AD)?",
    "What leave types need to be supported (annual, sick, maternity, etc.)?",
    "Is mobile browser support required, or desktop-only?",
    "Who is responsible for hosting and infrastructure — client IT or a cloud provider?",
    "Are there specific compliance requirements (GDPR, local labor law) for storing HR data?"
  ]
}
```

- [ ] **Step 3: Commit**

```bash
git add sample_input/ sample_output/
git commit -m "docs: add sample input requirement email and expected output"
```

---

## Task 10: End-to-End Run

Prerequisites before this task:
1. Download `credentials.json` from Google Cloud Console (Gmail API enabled, OAuth 2.0 Desktop client)
2. Fill in real values in `.env`

- [ ] **Step 1: Confirm all tests still pass**

```bash
pytest tests/ -v
```

Expected: 15 tests PASSED.

- [ ] **Step 2: Send a test email to your Gmail inbox**

Compose an email to your `SENDER_EMAIL` address with the contents of `sample_input/sample_requirement.txt` as the body. Leave it unread.

- [ ] **Step 3: Run the agent**

```bash
python main.py
```

Expected output (verbose):
```
> Entering new AgentExecutor chain...
Thought: I need to fetch the latest unread email first.
Action: gmail_reader_tool
Action Input: 
Observation: {"subject": "Web Portal Development Requirement", "from": "...", "body": "..."}
Thought: Now I'll analyze the email body with Claude.
Action: claude_analyzer_tool
Action Input: We need a web portal...
Observation: {"functional_requirements": [...], ...}
Thought: Now I'll send the analysis.
Action: gmail_sender_tool
Action Input: {"analysis": {...}, "original_subject": "Web Portal Development Requirement"}
Observation: Email sent successfully to internal@company.com...
Thought: All three tools called successfully
Final Answer: Done. Requirement analysis email sent.

✅ Agent finished: Done. Requirement analysis email sent.
```

On first run, a browser window opens for the OAuth2 consent screen. Sign in and grant access. `token.json` is saved automatically for future runs.

- [ ] **Step 4: Verify email received**

Check the `RECIPIENT_EMAIL` inbox. The email should arrive with:
- Subject: `RE: Requirements Analysis — Web Portal Development Requirement`
- 5 clearly labelled sections with numbered items

- [ ] **Step 5: Screenshot the received email for the deliverable**

- [ ] **Step 6: Final commit**

```bash
git add .
git commit -m "chore: complete end-to-end verification"
```

---

## Deliverables Checklist

| Item | Location |
|---|---|
| Prompt used | `prompt.py` → `SYSTEM_PROMPT` |
| Python script | `main.py` + `tools/` |
| Claude conversation | Verbose agent log printed to terminal during `python main.py` |
| Sample input | `sample_input/sample_requirement.txt` |
| Sample output | `sample_output/sample_analysis.json` |
| Email screenshot | Screenshot of received email in `RECIPIENT_EMAIL` inbox |
| Architecture diagram | ASCII diagram in design spec `docs/superpowers/specs/2026-06-15-requirement-analyzer-agent-design.md` |
