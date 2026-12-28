from __future__ import annotations
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field

class Severity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class Alert(BaseModel):
    alert_id: str
    source: str = "webhook"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    title: str
    description: str = ""
    severity: Severity = Severity.medium
    asset: str | None = None
    user: str | None = None
    source_ip: str | None = None
    indicators: list[str] = Field(default_factory=list)
    raw_data: dict[str, Any] = Field(default_factory=dict)

class Analysis(BaseModel):
    risk: Severity
    confidence: float = Field(ge=0, le=1)
    verdict: str
    explanation: str
    recommended_actions: list[str] = Field(default_factory=list)
    requires_human_approval: bool = True

class AlertResult(BaseModel):
    alert: Alert
    analysis: Analysis
    client_report: str
