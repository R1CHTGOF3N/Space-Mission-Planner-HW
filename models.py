"""
Space Mission Planner — Pydantic Models
Structured output schemas for LLM responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class MissionPhase(BaseModel):
    name: str = Field(description="Phase name, e.g. 'Trans-Lunar Injection'")
    duration_days: int = Field(description="Duration of this phase in days")
    description: str = Field(description="Brief description of what happens in this phase")


class MissionProfile(BaseModel):
    """
    Output of Node 2 — Mission Architect (LLM Call #1).
    Describes the full mission design.
    """
    mission_name: str = Field(description="Creative and descriptive mission name")
    destination: str = Field(description="Target destination")
    mission_type: str = Field(description="Type: crewed / robotic / cargo / scientific")
    duration_days: int = Field(description="Total mission duration in Earth days")
    delta_v_budget_km_s: float = Field(description="Required delta-v budget in km/s")
    crew_size: int = Field(description="Number of crew members (0 for robotic)")
    launch_window_year: int = Field(description="Estimated launch year")
    phases: List[MissionPhase] = Field(description="List of mission phases in order")
    technologies_required: List[str] = Field(description="Key technologies needed")
    primary_objectives: List[str] = Field(description="Main mission objectives")
    mission_description: str = Field(description="2-3 sentence mission overview")


class RiskEntry(BaseModel):
    risk_name: str = Field(description="Short name of the risk")
    likelihood: int = Field(ge=1, le=5, description="Likelihood score 1 (rare) to 5 (almost certain)")
    impact: int = Field(ge=1, le=5, description="Impact score 1 (minor) to 5 (catastrophic)")
    mitigation: str = Field(description="Recommended mitigation strategy")


class RiskAssessment(BaseModel):
    """
    Output of Node 3 — Risk Analyzer (LLM Call #2).
    Comprehensive mission risk analysis.
    """
    mission_name: str = Field(description="Mission name for reference")
    overall_risk_level: str = Field(description="Overall risk: Low / Medium / High / Critical")
    top_risks: List[RiskEntry] = Field(description="Top 3 mission risks")
    radiation_risk: str = Field(description="Crew radiation exposure risk: Low / Medium / High / Severe")
    success_probability: int = Field(ge=0, le=100, description="Estimated mission success probability %")
    go_no_go: str = Field(description="Recommendation: Go / No-Go / Conditional Go")
    go_no_go_justification: str = Field(description="One sentence justifying the Go/No-Go decision")
    estimated_cost_billion_usd: float = Field(description="Estimated total mission cost in billion USD")


class MissionState(BaseModel):
    """
    LangGraph StateGraph state — passed between all nodes.
    """
    # Input fields
    destination: str = ""
    mission_type: str = ""
    crew_size: int = 0
    special_requirements: str = ""

    # Node 2 output
    mission_profile: Optional[MissionProfile] = None

    # Node 3 output
    risk_assessment: Optional[RiskAssessment] = None

    # Node 4 output
    executive_summary: str = ""
    report_path: str = ""
