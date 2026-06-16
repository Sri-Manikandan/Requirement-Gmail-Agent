# Requirement Analyzer AI Agent — Design Spec
**Date:** 2026-06-15
**Status:** Approved

---

## Overview

A LangChain-based AI agent that automatically reads a client requirement email from Gmail, passes it to Claude for structured analysis, and sends a formatted report to a fixed internal email address — all via OAuth2-authenticated Gmail API.

---

## Architecture

```
main.py (LangChain Agent Executor)
    │
    ├── Tool 1: GmailReaderTool
    │     └── OAuth2 → Gmail API → fetch latest unread email
    │
    ├── Tool 2: ClaudeAnalyzerTool
    │     └── Anthropic SDK → claude-sonnet-4-6 → structured JSON analysis
    │
    └── Tool 3: GmailSenderTool
          └── OAuth2 → Gmail API → send formatted HTML email
```

**Agent flow:**
1. Agent calls `GmailReaderTool` → returns `{ subject, body, from }`
2. Agent calls `ClaudeAnalyzerTool` with email body → returns JSON with 5 sections
3. Agent calls `GmailSenderTool` with analysis + metadata → sends email to fixed recipient

---

## Project Structure

```
ai-agent-assignment/
├── main.py                    # LangChain agent entry point
├── prompt.py                  # Claude system prompt
├── email_template.py          # HTML email formatter
├── tools/
│   ├── gmail_reader_tool.py   # Fetches latest unread Gmail
│   ├── claude_analyzer_tool.py # Calls Claude, returns JSON
│   └── gmail_sender_tool.py   # Sends formatted email via Gmail API
├── sample_input/
│   └── sample_requirement.txt # Example client requirement email
├── sample_output/
│   └── sample_analysis.json   # Example Claude JSON output
├── credentials.json           # Google OAuth2 client secret (gitignored)
├── token.json                 # Auto-generated OAuth token (gitignored)
├── .env                       # API keys and config (gitignored)
├── .gitignore
└── requirements.txt
```

---

## Components

### GmailReaderTool (`tools/gmail_reader_tool.py`)
- Authenticates via OAuth2 using `credentials.json` / `token.json`
- Fetches the latest unread email from INBOX using Gmail API
- Returns: `{ "subject": str, "body": str, "from": str }`
- Scopes: `gmail.readonly`

### ClaudeAnalyzerTool (`tools/claude_analyzer_tool.py`)
- Receives the email body string
- Calls `claude-sonnet-4-6` via Anthropic SDK with the system prompt from `prompt.py`
- Parses and validates the JSON response
- Returns structured dict with 5 keys: `functional_requirements`, `non_functional_requirements`, `risks`, `assumptions`, `questions_to_client`
- On malformed JSON: retries once, then raises

### GmailSenderTool (`tools/gmail_sender_tool.py`)
- Receives analysis JSON + original email metadata
- Renders HTML email using `email_template.py`
- Sends via Gmail API to `RECIPIENT_EMAIL` from `.env`
- Scopes: `gmail.send`

### prompt.py
```
You are a senior business analyst. A client has sent a requirement email.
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
- Return ONLY valid JSON, no explanation
```

### email_template.py
Renders the analysis JSON into a structured plain-text + HTML email:
```
Subject: RE: Requirements Analysis — [Original Subject]

📋 FUNCTIONAL REQUIREMENTS
⚙️  NON-FUNCTIONAL REQUIREMENTS
⚠️  RISKS
📌 ASSUMPTIONS
❓ QUESTIONS TO CLIENT
```

---

## Configuration (`.env`)

```
ANTHROPIC_API_KEY=sk-ant-...
SENDER_EMAIL=yourgmail@gmail.com
RECIPIENT_EMAIL=internal@company.com
```

---

## Dependencies (`requirements.txt`)

```
anthropic
langchain
langchain-anthropic
google-auth
google-auth-oauthlib
google-api-python-client
python-dotenv
```

---

## Setup Steps (One-Time)

1. Google Cloud Console → Enable Gmail API → Download `credentials.json`
2. First `python main.py` run triggers browser OAuth2 consent → `token.json` auto-saved
3. Add `ANTHROPIC_API_KEY`, `SENDER_EMAIL`, `RECIPIENT_EMAIL` to `.env`
4. `pip install -r requirements.txt`
5. `python main.py`

---

## Error Handling

| Scenario | Behavior |
|---|---|
| No unread emails in INBOX | Agent logs "No new emails" and exits cleanly |
| Claude returns malformed JSON | Retry once; raise `ValueError` if still invalid |
| Gmail API auth failure | Print instructions to delete `token.json` and re-run OAuth |
| Missing `.env` keys | Raise `EnvironmentError` with missing key name at startup |

---

## Deliverables Mapping

| Assignment Deliverable | Source |
|---|---|
| Prompt used | `prompt.py` |
| Python Script | `main.py` + `tools/` |
| Claude conversation | Agent run log printed to stdout |
| Sample input | `sample_input/sample_requirement.txt` |
| Sample output | `sample_output/sample_analysis.json` |
| Email received screenshot | Gmail inbox screenshot after run |
| Architecture diagram | ASCII diagram in this spec / README |
