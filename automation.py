import os
import requests

class Automator:
    def __init__(self, n8n_webhook_url=None):
        self.webhook_url = n8n_webhook_url or os.environ.get("N8N_WEBHOOK_URL")

    def send_email_summary(self, user_email, query, answer):
        """
        Triggers an n8n webhook to send an email summary of the query and the answer.
        """
        if not self.webhook_url:
            print("N8N_WEBHOOK_URL is not set. Skipping automation.")
            return False

        payload = {
            "email": user_email,
            "query": query,
            "summary": answer
        }

        try:
            response = requests.post(self.webhook_url, json=payload, timeout=5)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Failed to trigger webhook: {e}")
            return False
