import re
from typing import Dict, Optional



def validate_email(email: str) -> bool:
    """
    Validate email format using regex.
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def mock_lead_capture(name: str, email: str, platform: str) -> Dict:
    """
    Mock function to simulate backend lead capture.
    This MUST be called only after all required fields are collected.
    """

    print("\n" + "=" * 50)
    print("🎉 LEAD CAPTURED SUCCESSFULLY")
    print("=" * 50)
    print(f"Name     : {name}")
    print(f"Email    : {email}")
    print(f"Platform : {platform}")
    print("=" * 50 + "\n")

    return {
        "success": True,
        "message": "Lead captured successfully",
        "lead": {
            "name": name,
            "email": email,
            "platform": platform
        }
    }


def can_capture_lead(lead_state: Dict) -> bool:
    """
    Ensures lead capture tool is not triggered prematurely.
    Enforces assignment rule strictly.
    """

    required_fields = ["name", "email", "platform"]

    for field in required_fields:
        if field not in lead_state or not lead_state[field]:
            return False

    if not validate_email(lead_state["email"]):
        return False

    return True


def safe_lead_capture(lead_state: Dict) -> Dict:
    """
    Safe wrapper that checks readiness before calling mock_lead_capture.
    This is what your agent / LangGraph should call.
    """

    if not can_capture_lead(lead_state):
        return {
            "success": False,
            "message": "Lead information incomplete. Cannot capture lead yet."
        }

    return mock_lead_capture(
        name=lead_state["name"],
        email=lead_state["email"],
        platform=lead_state["platform"]
    )
