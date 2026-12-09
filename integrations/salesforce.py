
import os
import requests


def create_student_enquiry(student_name, email, enquiry):
    access_token = os.getenv("SALESFORCE_ACCESS_TOKEN")
    instance_url = os.getenv("SALESFORCE_INSTANCE_URL")

    if not access_token or not instance_url:
        return {
            "success": False,
            "message": "Salesforce credentials are not configured"
        }

    url = instance_url.rstrip("/") + "/services/data/vXX.X/sobjects/Lead/"

    headers = {
        "Authorization": "Bearer " + access_token,
        "Content-Type": "application/json"
    }

    data = {
        "LastName": student_name,
        "Company": "SmartCampus 360",
        "Email": email,
        "Description": enquiry
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=20
        )

        if response.ok:
            return {
                "success": True,
                "message": "Student enquiry sent to Salesforce",
                "record": response.json()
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
