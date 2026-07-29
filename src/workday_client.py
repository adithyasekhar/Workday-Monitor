import requests
import os

class WorkdayClient:

    def __init__(self):
        self.tenant        = os.getenv("WORKDAY_TENANT")
        self.token_url     = os.getenv("WORKDAY_TOKEN_URL")
        self.client_id     = os.getenv("WORKDAY_CLIENT_ID")
        self.client_secret = os.getenv("WORKDAY_CLIENT_SECRET")
        self.refresh_token = os.getenv("WORKDAY_REFRESH_TOKEN")
        self.report_url    = os.getenv("WORKDAY_REPORT_URL")
        self.access_token  = None

    def get_access_token(self):
        print("[Workday] Getting access token...")
        response = requests.post(
            self.token_url,
            data={
                "grant_type":    "refresh_token",
                "refresh_token": self.refresh_token,
                "client_id":     self.client_id,
                "client_secret": self.client_secret,
            }
        )
        if response.status_code != 200:
            print(f"[Workday] ERROR getting token: {response.text}")
            return None
        self.access_token = response.json().get("access_token")
        print("[Workday] Access token obtained successfully.")
        return self.access_token

    def get_integration_runs(self):
        token = self.get_access_token()
        if not token:
            return []
        print("[Workday] Fetching integration run report...")
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
        response = requests.get(self.report_url, headers=headers)
        if response.status_code != 200:
            print(f"[Workday] ERROR fetching report: {response.text}")
            return []
        data = response.json()
        runs = []
        for entry in data.get("Report_Entry", []):
            runs.append({
                "integration_name": entry.get("Integration_System_Name", "Unknown"),
                "status":           entry.get("Integration_Status", "Unknown"),
                "initiated_on":     entry.get("Initiated_On", ""),
                "completed_on":     entry.get("Completed_On", ""),
                "error_message":    entry.get("Error_Message", ""),
            })
        print(f"[Workday] Found {len(runs)} integration run(s).")
        return runs

    def get_failed_runs(self):
        all_runs = self.get_integration_runs()
        failure_statuses = ["Failed", "Error", "Warning", "Terminated"]
        failed = [
            run for run in all_runs
            if any(s.lower() in run["status"].lower()
                   for s in failure_statuses)
        ]
        print(f"[Workday] {len(failed)} failed integration(s) found.")
        return failed