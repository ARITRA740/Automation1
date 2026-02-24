from router import classify_tier, is_low_confidence, route_lead


def test_classify_tier_leadership():
    assert classify_tier("Director of Revenue Operations") == "Tier 1"


def test_classify_tier_execution():
    assert classify_tier("Engineering Manager") == "Tier 2"


def test_low_confidence_persona_too_long():
    ai = {
        "persona_summary": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twentyone",
        "pain_point": "pricing automation challenges",
        "outreach_angle": "TechSparks follow-up outreach"
    }
    assert is_low_confidence(ai) is True


def test_route_manual_review_when_low_confidence():
    lead = {"Name": "Asha Verma", "Company": "Acme", "JobTitle": "Head of Growth", "LinkedInURL": ""}
    ai = {"persona_summary": "", "pain_point": "", "outreach_angle": ""}
    result = route_lead(lead, ai, duplicate_found=False)
    assert result["action"] == "MANUAL_REVIEW"


def test_route_tier1_email_only_no_linkedin():
    lead = {"Name": "Asha Verma", "Company": "Acme", "JobTitle": "Head of Growth", "LinkedInURL": ""}
    ai = {
        "persona_summary": "Growth leader building omnichannel category playbooks.",
        "pain_point": "Limited real-time pricing intelligence across channels.",
        "outreach_angle": "TechSparks conversations often trigger GTM stack modernization."
    }
    result = route_lead(lead, ai, duplicate_found=False)
    assert result["action"] == "ROUTE"
    assert result["tier"] == "Tier 1"
    assert result["status"] == "Email Only"


def test_route_tier2_with_linkedin():
    lead = {
        "Name": "Rohan Singh",
        "Company": "Acme",
        "JobTitle": "Data Engineer",
        "LinkedInURL": "https://www.linkedin.com/in/rohan-singh/"
    }
    ai = {
        "persona_summary": "Data practitioner focused on pipeline reliability and reporting.",
        "pain_point": "Data automation gaps slow pricing intelligence updates.",
        "outreach_angle": "TechSparks attendees often evaluate automation acceleration."
    }
    result = route_lead(lead, ai, duplicate_found=False)
    assert result["action"] == "ROUTE"
    assert result["tier"] == "Tier 2"
    assert result["status"] == "Routed"
