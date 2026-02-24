import os
import sys
from typing import Any, Dict, Optional

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from router.router import route_lead


app = FastAPI(title="GTM Router API", version="1.0.0")
EXPECTED_API_KEY = os.getenv("ROUTER_API_KEY", "").strip()


class LeadPayload(BaseModel):
    Name: str
    Company: str
    JobTitle: str
    Email: Optional[str] = None
    LinkedInURL: Optional[str] = None


class RouteRequest(BaseModel):
    lead: LeadPayload
    ai_output: Dict[str, Any] = Field(default_factory=dict)
    duplicate_found: bool = False


@app.get("/")
def root() -> Dict[str, Any]:
    return {
        "service": "gtm-router",
        "status": "ok",
        "endpoints": ["/health", "/route"]
    }


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/route")
def route(req: RouteRequest, x_api_key: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    if EXPECTED_API_KEY and x_api_key != EXPECTED_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return route_lead(
        lead=req.lead.model_dump(),
        ai_output=req.ai_output,
        duplicate_found=req.duplicate_found
    )
