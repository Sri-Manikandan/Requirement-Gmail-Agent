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
