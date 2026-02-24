import re
from typing import Any, Dict


LEADERSHIP_RE = re.compile(r"\b(founder|ceo|cto|vp|director|head)\b", re.IGNORECASE)
EXECUTION_RE = re.compile(r"\b(manager|lead|engineer|associate)\b", re.IGNORECASE)
TOPIC_RE = re.compile(r"(pricing|intelligence|automation|assortment|data)", re.IGNORECASE)
EVENT_RE = re.compile(r"techsparks", re.IGNORECASE)


def classify_tier(job_title: str) -> str:
    title = (job_title or "").strip()
    if LEADERSHIP_RE.search(title):
        return "Tier 1"
    if EXECUTION_RE.search(title):
        return "Tier 2"
    return "Tier 2"


def _word_count(text: str) -> int:
    return len(re.findall(r"\S+", text or ""))


def is_low_confidence(ai_output: Dict[str, Any]) -> bool:
    persona_summary = (ai_output.get("persona_summary") or "").strip()
    pain_point = (ai_output.get("pain_point") or "").strip()
    outreach_angle = (ai_output.get("outreach_angle") or "").strip()

    if not persona_summary or not pain_point or not outreach_angle:
        return True
    if _word_count(persona_summary) > 20:
        return True
    if not TOPIC_RE.search(pain_point):
        return True
    if not EVENT_RE.search(outreach_angle):
        return True
    return False


def first_name(full_name: str) -> str:
    parts = (full_name or "").strip().split()
    return parts[0] if parts else "there"


def solution_area(tier: str) -> str:
    if tier == "Tier 1":
        return "Market Intelligence and Assortment Insights"
    return "Data Automation"


def sender_profile(tier: str) -> str:
    if tier == "Tier 1":
        return "CEO/Founder Profile"
    return "SDR/Automation Engineer Profile"


def channel_for(tier: str, linkedin_found: bool) -> str:
    if tier == "Tier 1":
        if linkedin_found:
            return "LinkedIn Manual Draft + High-level Email"
        return "High-level Email"
    return "Automated Email via Gmail"


def build_message(name: str, company: str, pain_point: str, tier: str) -> str:
    return (
        f"Hi {first_name(name)}, caught your profile on the TechSparks attendee list. "
        f"Given your role at {company}, I thought you'd find our work on {pain_point} relevant. "
        f"I'm currently working with a YC-backed company specializing in {solution_area(tier)}. "
        f"Would you be open to a quick intro?"
    )


def route_lead(lead: Dict[str, Any], ai_output: Dict[str, Any], duplicate_found: bool) -> Dict[str, Any]:
    if duplicate_found:
        return {
            "action": "SKIP",
            "status": "Duplicate",
            "reason": "Email or Name+Company already exists in processed sheet"
        }

    tier = classify_tier(lead.get("JobTitle", ""))
    linkedin_url = (lead.get("LinkedInURL") or "").strip()
    linkedin_found = bool(linkedin_url)

    if is_low_confidence(ai_output):
        return {
            "action": "MANUAL_REVIEW",
            "status": "Manual Review",
            "tier": tier,
            "linkedin_url": linkedin_url
        }

    status = "Routed" if linkedin_found else "Email Only"
    pain_point = ai_output.get("pain_point", "data automation")

    return {
        "action": "ROUTE",
        "status": status,
        "tier": tier,
        "channel": channel_for(tier, linkedin_found),
        "sender_profile": sender_profile(tier),
        "solution_area": solution_area(tier),
        "email_body": build_message(
            name=lead.get("Name", ""),
            company=lead.get("Company", "your company"),
            pain_point=pain_point,
            tier=tier
        ),
        "linkedIn_url": linkedin_url
    }
