# End-to-End Build Guide

## 1) Google Sheets Setup

Create tabs:
- `Leads_Raw`
- `Leads_Processed`
- `Manual_Review`
- `Run_Log`

`Leads_Raw` columns:
- `Name`
- `Company`
- `JobTitle`
- `Email`
- `Processed`

`Leads_Processed` columns:
- `Name`
- `Company`
- `JobTitle`
- `Email`
- `LinkedInURL`
- `Tier`
- `Status`
- `PersonaSummary`
- `PainPoint`
- `OutreachAngle`
- `SenderProfile`
- `Channel`
- `ProcessedAt`

`Manual_Review` columns:
- `Name`
- `Company`
- `JobTitle`
- `Email`
- `LinkedInURL`
- `Tier`
- `PersonaSummary`
- `PainPoint`
- `OutreachAngle`
- `Reason`
- `CreatedAt`

`Run_Log` columns:
- `Status`
- `Name`
- `Company`
- `Email`
- `Timestamp`

## 2) OpenAI Structured Output Setup

Use file:
- `openai/response_format.gtm_persona.json`

System prompt:
- `You are a GTM Strategist. Analyze the user's Job Title and Company. Output a JSON object with: persona_summary (Max 20 words), pain_point (related to pricing intelligence or data automation in their industry), outreach_angle (specific hook for TechSparks attendees). No extra keys.`

User input template:
- `Name: {{Name}}`
- `Company: {{Company}}`
- `JobTitle: {{JobTitle}}`
- `Event: TechSparks 2026`

Model:
- `gpt-4o-mini`

## 3) Python Router Service

From `router/`:

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Route endpoint:
- `POST /route`

Request body:

```json
{
  "lead": {
    "Name": "Asha Verma",
    "Company": "Acme",
    "JobTitle": "Head of Growth",
    "Email": "asha@acme.com",
    "LinkedInURL": ""
  },
  "ai_output": {
    "persona_summary": "Growth leader optimizing omnichannel performance.",
    "pain_point": "Limited pricing intelligence for assortment decisions.",
    "outreach_angle": "TechSparks attendees often evaluate GTM systems post-event."
  },
  "duplicate_found": false
}
```

## 4) Make Scenario Wiring

Reference:
- `make/blueprint.techsparks-2026.json`

Module order:
1. Search unprocessed rows in `Leads_Raw`.
2. Search duplicates in `Leads_Processed` by `Email` OR (`Name` + `Company`).
3. Skip and log duplicates.
4. LinkedIn search via SerpApi query:
   - `site:linkedin.com/in/ {{Name}} {{Company}}`
5. Extract LinkedIn URL.
6. Apply regex seniority logic:
   - Tier 1: Founder|CEO|CTO|VP|Director|Head
   - Tier 2: Manager|Lead|Engineer|Associate
7. Call OpenAI with strict schema.
8. Apply deterministic confidence gate:
   - `persona_summary` > 20 words => low confidence
   - missing `TechSparks` in outreach angle => low confidence
   - missing topic keyword in pain point => low confidence
9. If low confidence => write to `Manual_Review`.
10. Else route:
    - Tier 1 => LinkedIn manual draft queue + Gmail draft from CEO/Founder profile.
    - Tier 2 => Gmail auto-send from SDR/Automation profile.
11. Persist outcome in `Leads_Processed`.
12. Mark source row as processed.

## 5) Google Apps Script Bridge (Optional)

Use:
- `apps_script/Code.gs`

Script properties:
- `ROUTER_ENDPOINT` = e.g. `https://your-router.example.com`
- `ROUTER_API_KEY` = shared secret (optional)

## 6) Operational Guardrails

- Duplicate skip is mandatory before enrichment/AI.
- No AI free-text parsing; only strict schema fields are consumed.
- If LinkedIn URL missing, status is always `Email Only`.
- If AI fails quality gate, no automated outreach is sent.

