import os
from datetime import datetime

import requests


def _adaptive_card_payload(body_blocks):
    """Wrap Adaptive Card body blocks in the envelope Teams Workflows webhooks expect."""
    return {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.4",
                    "body": body_blocks,
                },
            }
        ],
    }


class TeamsNotifier:

    def __init__(self):
        self.webhook_url = os.getenv("TEAMS_WEBHOOK_URL")

    def _post(self, payload):
        response = requests.post(
            self.webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
        # Power Automate Workflows webhooks return 202 Accepted; legacy webhooks 200.
        if response.status_code in (200, 202):
            return True
        print(f"[Teams] ERROR: {response.status_code} {response.text}")
        return False

    def send_alert(self, failed_run: dict, diagnosis: str):
        integration_name = failed_run.get("integration_name", "Unknown")
        status           = failed_run.get("status", "Unknown")
        initiated_on     = failed_run.get("initiated_on", "Unknown")
        error_message    = failed_run.get("error_message", "No details")
        timestamp        = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"[Teams] Sending alert for: {integration_name}")

        body = [
            {
                "type": "TextBlock",
                "text": "🚨 Integration Failure Detected",
                "weight": "Bolder",
                "size": "Large",
                "color": "Attention",
            },
            {"type": "TextBlock", "text": f"Detected at {timestamp}", "isSubtle": True},
            {
                "type": "FactSet",
                "facts": [
                    {"title": "Integration", "value": integration_name},
                    {"title": "Status", "value": status},
                    {"title": "Failed At", "value": initiated_on},
                    {"title": "Raw Error", "value": (error_message or "No details")[:300]},
                ],
            },
            {
                "type": "TextBlock",
                "text": "🤖 AI Diagnosis (Claude)",
                "weight": "Bolder",
                "size": "Medium",
                "separator": True,
            },
            {"type": "TextBlock", "text": diagnosis, "wrap": True},
        ]

        if self._post(_adaptive_card_payload(body)):
            print("[Teams] Alert sent successfully.")

    def send_all_clear(self):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        body = [
            {
                "type": "TextBlock",
                "text": "✅ All Integrations Healthy",
                "weight": "Bolder",
                "size": "Large",
                "color": "Good",
            },
            {"type": "TextBlock", "text": f"Last checked: {timestamp}", "isSubtle": True},
            {"type": "TextBlock", "text": "No failed integrations found.", "wrap": True},
        ]
        if self._post(_adaptive_card_payload(body)):
            print("[Teams] All-clear message sent.")
