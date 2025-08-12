from __future__ import annotations

from typing import List, Dict, Any
from pydantic import BaseModel, HttpUrl, Field


class SandboxConfig(BaseModel):
    posmw_base_url: HttpUrl
    client_id: str = Field(min_length=1)
    client_secret: str = Field(min_length=1)
    branch_id: str = Field(min_length=1)
    shared_secret: str | None = None
    order_id: str | None = None


class TestCaseResult(BaseModel):
    name: str
    passed: bool
    details: Dict[str, Any] | None = None


class TestRunResult(BaseModel):
    all_passed: bool
    results: List[TestCaseResult] 