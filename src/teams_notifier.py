import requests
import os
from datetime import datetime

class TeamsNotifier:

    def _init_(self):
        self.webhook_url = os.getenv("TEAMS_WEBHOOK_URL")

    def send_alert(self, failed_run: dict, diagnosis: str):
        integration_name = failed_run.get("integration_name", "Unknown")
        status           = failed_run.get("status", "Unknown")
        initiated_on     = failed_run.get("initiated_on", "Unknown")
        error_message    = failed_run.get("error_message", "No details")
        timestamp        = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"[Teams] Sending alert for: {integration_name}")

        card = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "FF0000",
            "summary": f"Workday Integration Failed: {integration_name}",
            "sections": [
                {
                    "activityTitle": "🚨 Integration Failure Detected",
                    "activitySubtitle": f"Detected at {timestamp}",
                    "facts": [
                        {"name": "Integration Name", "value": integration_name},
                        {"name": "Status",           "value": status},
                        {"name": "Failed At",        "value": initiated_on},
                        {"name": "Raw Error",        "value": error_message[:300]}
                    ],
                    "markdown": True
                },
                {
                    "activityTitle": "🤖 AI Diagnosis (Claude)",
                    "text": diagnosis,
                    "markdown": True
                }
            ]
        }

        response = requests.post(
            self.webhook_url,
            json=card,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print(f"[Teams] Alert sent successfully.")
        else:
            print(f"[Teams] ERROR: {response.status_code} {response.text}")

    def send_all_clear(self):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        card = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "00CC00",
            "summary": "Workday Integrations: All Clear",
            "sections": [{
                "activityTitle": "✅ All Integrations Healthy",
                "activitySubtitle": f"Last checked: {timestamp}",
                "text": "No failed integrations found.",
                "markdown": True
            }]
        }
        requests.post(
            self.webhook_url,
            json=card,
            headers={"Content-Type": "application/json"}
        )
        print("[Teams] All-clear message sent.")