# AI Requirement Analysis Agent

An AI-powered agent that automatically reads client requirement emails from Gmail, analyzes them using Claude AI, and sends a structured analysis report to your internal team.

## Architecture

![Architecture Diagram](architecture.png)

The agent follows a three-step ReAct loop orchestrated by LangGraph:

1. **Read** — Fetches the latest unread email from Gmail
2. **Analyze** — Sends the email body to Claude for structured requirement extraction
3. **Send** — Emails the formatted analysis report to the internal team

## Features

- Extracts functional and non-functional requirements from plain-language emails
- Identifies risks, assumptions, and clarifying questions automatically
- Delivers a formatted HTML + plain-text report via Gmail
- Fully agentic — one command does everything end to end

## Project Structure

```
.
├── main.py                     # Entry point — builds and runs the LangGraph agent
├── prompt.py                   # System prompt for the Claude analyzer
├── email_template.py           # HTML/plain-text email formatter
├── tools/
│   ├── gmail_auth.py           # OAuth2 Gmail service setup
│   ├── gmail_reader_tool.py    # LangChain tool: fetch latest unread email
│   ├── claude_analyzer_tool.py # LangChain tool: analyze email with Claude
│   └── gmail_sender_tool.py    # LangChain tool: send analysis report
├── sample_input/
│   └── sample_requirement.txt  # Example client requirement email
├── sample_output/
│   ├── sample_analysis.json    # Example structured analysis output
│   ├── output1.png             # Sample report screenshot
│   └── output2.png             # Sample report screenshot
├── requirements.txt
└── .env                        # API keys and email config (not committed)
```

## Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com/)
- A Google Cloud project with the Gmail API enabled and OAuth 2.0 credentials

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
SENDER_EMAIL=you@example.com
RECIPIENT_EMAIL=team@example.com
```

### 3. Set up Gmail OAuth credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/) and enable the **Gmail API**.
2. Create **OAuth 2.0 Client ID** credentials (Desktop app) and download the file as `credentials.json` in the project root.
3. On first run, a browser window will open for you to authorize Gmail access. A `token.json` file will be saved for subsequent runs.

> `credentials.json` and `token.json` are excluded from version control via `.gitignore`.

## Usage

```bash
python main.py
```

The agent will:
1. Fetch the latest unread email from the authorized Gmail inbox
2. Analyze the email body and extract structured requirements
3. Send the formatted report to `RECIPIENT_EMAIL`
4. Print a confirmation message when done

## Analysis Output Format

The Claude analyzer returns a JSON object with five sections:

```json
{
  "functional_requirements": ["..."],
  "non_functional_requirements": ["..."],
  "risks": ["..."],
  "assumptions": ["..."],
  "questions_to_client": ["..."]
}
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent framework | [LangGraph](https://github.com/langchain-ai/langgraph) (ReAct agent) |
| LLM | Claude Sonnet 4.6 via [LangChain Anthropic](https://python.langchain.com/docs/integrations/chat/anthropic/) |
| Requirement analysis | Claude Sonnet 4.6 via [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python) |
| Email integration | Gmail API (google-api-python-client) |
