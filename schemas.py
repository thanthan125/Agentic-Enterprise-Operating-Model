# app/schemas.py
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class CEOPlanRequest(BaseModel):
    ceo_prompt: str
    model: str = Field(default="")
    constraints: Dict[str, Any] = Field(default_factory=dict)

class CEOChatRequest(BaseModel):
    plan_id: str
    message: str
    model: str = Field(default="")
    target_agents: List[str] = Field(default_factory=list)  # empty => auto-select

class AgentResponse(BaseModel):
    agent_name: str
    assumptions: List[str]
    plan_steps: List[str]
    dependencies: List[str]
    budget_impact: Dict[str, Any]
    headcount_impact: Dict[str, Any]
    risks: List[str]
    kpis: List[Dict[str, str]]
    confidence: float
    what_would_change_my_mind: List[str]
    citations_internal: List[str] = Field(default_factory=list)
    citations_external: List[str] = Field(default_factory=list)
    artifact: Dict[str, Any] = Field(default_factory=dict)

class ArtifactBundle(BaseModel):
    sales_playbook: Optional[Dict[str, Any]] = None
    marketing_brief: Optional[Dict[str, Any]] = None
    finance_forecast: Optional[Dict[str, Any]] = None
    ops_workflow: Optional[Dict[str, Any]] = None
    support_triage: Optional[Dict[str, Any]] = None
    hr_plan: Optional[Dict[str, Any]] = None

class CEODashboard(BaseModel):
    plan_id: str
    status: str
    prompt: str
    plan_options: List[Dict[str, Any]]
    department_plans: List[AgentResponse]
    artifacts: ArtifactBundle
    conflicts_found: List[str]
    approvals_required: List[Dict[str, Any]]
    kpi_measurement_plan: List[Dict[str, Any]]
    audit_log_ids: List[str]
