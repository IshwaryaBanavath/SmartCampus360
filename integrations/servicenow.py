
import os
import requests
from requests.auth import HTTPBasicAuth


def create_support_ticket(student_name, short_description, description):
    instance_url = os.getenv("SERVICENOW_INSTANCE_URL")
    username = os.getenv("SERVICENOW_USERNAME")
    password = os.getenv("SERVICENOW_PASSWORD")

    if not instance_url or not username or not password:
        return {
            "success": False,
            "message": "ServiceNow credentials are not configured"
        }

    url = instance_url.rstrip("/") + "/api/now/table/incident"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    data = {
        "short_description": short_description,
        "description": description,
        "caller_id": "",
        "category": "inquiry"
    }

    try:
        response = requests.post(
            url,
            auth=HTTPBasicAuth(username, password),
            headers=headers,
            json=data,
            timeout=20
        )

        if response.ok:
            result = response.json().get("result", {})
            return {
                "success": True,
                "message": "Support ticket created successfully",
                "ticket_number": result.get("number")
            }

        return {
            "success": False,
            "message": response.text
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "message": str(error)
        }
