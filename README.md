# AI-Native GTM Automation (TechSparks 2026)

Production-ready reference implementation for:
- Make.com orchestration blueprint
- OpenAI Structured Outputs schema (`gpt-4o-mini`)
- Deterministic routing logic (Tier 1 vs Tier 2)
- Google Apps Script bridge (calls Python service)

## Project Structure

- `make/blueprint.techsparks-2026.json`: Make scenario blueprint spec
- `openai/response_format.gtm_persona.json`: exact `response_format` payload
- `router/router.py`: core deterministic routing engine
- `router/app.py`: FastAPI service wrapper
- `router/requirements.txt`: Python dependencies
- `router/tests/test_router.py`: unit tests
- `apps_script/Code.gs`: Google Apps Script bridge
- `config/sample.env`: environment variable template

## Core Rules Implemented

- LinkedIn lookup query:
  - `site:linkedin.com/in/ [Name] [Company]`
- Seniority:
  - Tier 1: `Founder|CEO|CTO|VP|Director|Head`
  - Tier 2: `Manager|Lead|Engineer|Associate`
  - default: Tier 2
- Error handling:
  - No LinkedIn URL -> `Status = Email Only`
  - Low confidence AI output -> `Manual Review`
  - Duplicate by `Email` or `Name+Company` -> skip

## Run Router Service

```bash
cd router
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Run Tests

```bash
cd router
pytest -q
```

