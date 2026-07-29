import anthropic
import os

class ClaudeAnalyzer:

    def __init__(self):
        self.client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )

    def analyze_failure(self, failed_run: dict) -> str:
        integration_name = failed_run.get("integration_name", "Unknown")
        status           = failed_run.get("status", "Unknown")
        error_message    = failed_run.get("error_message", "No error message")
        initiated_on     = failed_run.get("initiated_on", "Unknown time")

        print(f"[Claude] Analyzing failure for: {integration_name}")

        prompt = f"""
You are a Workday integration expert helping an HR team understand 
why one of their integrations failed.

Failure details:
- Integration Name: {integration_name}
- Status: {status}
- Failed At: {initiated_on}
- Error Message: {error_message}

Please provide:
1. Plain English explanation of what went wrong (2-3 sentences, no jargon)
2. Most likely root cause
3. Suggested next steps to fix it (numbered list)
4. Urgency level: LOW / MEDIUM / HIGH and why

Keep it simple and clear for a non-developer HR team.
"""
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        diagnosis = message.content[0].text
        print(f"[Claude] Diagnosis complete for: {integration_name}")
        return diagnosis