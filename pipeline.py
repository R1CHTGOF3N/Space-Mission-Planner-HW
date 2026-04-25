"""
Space Mission Planner — LangGraph Pipeline
Automated mission planning using LLM + Pydantic Structured Outputs.

Usage:
    python pipeline.py

Requires:
    pip install langgraph langchain-google-genai pydantic openpyxl
    export GOOGLE_API_KEY="your-key-here"
"""

import os
import json
from typing import Any
from datetime import datetime

from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from models import MissionState, MissionProfile, RiskAssessment
from prompts import (
    SYSTEM_MISSION_ARCHITECT,
    PROMPT_MISSION_ARCHITECT,
    SYSTEM_RISK_ANALYZER,
    PROMPT_RISK_ANALYZER,
    SYSTEM_REPORT_GENERATOR,
    PROMPT_REPORT_INTRO,
)


# ─────────────────────────────────────────────
# LLM Setup
# ─────────────────────────────────────────────

from langchain_groq import ChatGroq

def get_llm(temperature: float = 0.3):
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=temperature,
        api_key=os.environ.get("GROQ_API_KEY"),
    )


# ─────────────────────────────────────────────
# Node 1 — Input Validator
# ─────────────────────────────────────────────

def node_input_validator(state: MissionState) -> MissionState:
    """
    Node 1: Validates and normalizes mission inputs.
    No LLM call — pure logic.
    """
    print(f"\n[Node 1] Validating mission parameters...")
    print(f"  Destination     : {state.destination}")
    print(f"  Mission Type    : {state.mission_type}")
    print(f"  Crew Size       : {state.crew_size}")
    print(f"  Special Req.    : {state.special_requirements or 'None'}")

    # Normalize mission type
    valid_types = {"crewed", "robotic", "cargo", "scientific"}
    mission_type = state.mission_type.lower().strip()
    if mission_type not in valid_types:
        mission_type = "scientific"  # default fallback

    # Clamp crew size
    crew_size = max(0, min(state.crew_size, 20))

    return MissionState(
        destination=state.destination.strip(),
        mission_type=mission_type,
        crew_size=crew_size,
        special_requirements=state.special_requirements.strip(),
    )


# ─────────────────────────────────────────────
# Node 2 — Mission Architect (LLM Call #1)
# ─────────────────────────────────────────────

def node_mission_architect(state: MissionState) -> MissionState:
    """
    Node 2: Calls LLM to design a full mission profile.
    Uses Pydantic structured output via .with_structured_output().
    """
    print(f"\n[Node 2] Designing mission profile (LLM Call #1)...")

    llm = get_llm(temperature=0.4)
    structured_llm = llm.with_structured_output(MissionProfile)

    prompt = PROMPT_MISSION_ARCHITECT.format(
        destination=state.destination,
        mission_type=state.mission_type,
        crew_size=state.crew_size,
        special_requirements=state.special_requirements or "None",
    )

    messages = [
        SystemMessage(content=SYSTEM_MISSION_ARCHITECT),
        HumanMessage(content=prompt),
    ]

    profile: MissionProfile = structured_llm.invoke(messages)
    print(f"  Mission Name    : {profile.mission_name}")
    print(f"  Duration        : {profile.duration_days} days")
    print(f"  Delta-v Budget  : {profile.delta_v_budget_km_s} km/s")
    print(f"  Launch Year     : {profile.launch_window_year}")
    print(f"  Phases          : {len(profile.phases)}")

    return MissionState(
        destination=state.destination,
        mission_type=state.mission_type,
        crew_size=state.crew_size,
        special_requirements=state.special_requirements,
        mission_profile=profile,
    )


# ─────────────────────────────────────────────
# Node 3 — Risk Analyzer (LLM Call #2)
# ─────────────────────────────────────────────

def node_risk_analyzer(state: MissionState) -> MissionState:
    """
    Node 3: Calls LLM to perform a full risk assessment.
    Uses Pydantic structured output.
    """
    print(f"\n[Node 3] Analyzing mission risks (LLM Call #2)...")

    profile = state.mission_profile
    llm = get_llm(temperature=0.2)
    structured_llm = llm.with_structured_output(RiskAssessment)

    prompt = PROMPT_RISK_ANALYZER.format(
        mission_name=profile.mission_name,
        destination=profile.destination,
        mission_type=profile.mission_type,
        duration_days=profile.duration_days,
        crew_size=profile.crew_size,
        technologies=", ".join(profile.technologies_required),
        phases=", ".join([p.name for p in profile.phases]),
    )

    messages = [
        SystemMessage(content=SYSTEM_RISK_ANALYZER),
        HumanMessage(content=prompt),
    ]

    risk: RiskAssessment = structured_llm.invoke(messages)
    print(f"  Risk Level      : {risk.overall_risk_level}")
    print(f"  Success Prob.   : {risk.success_probability}%")
    print(f"  Go/No-Go        : {risk.go_no_go}")
    print(f"  Est. Cost       : ${risk.estimated_cost_billion_usd}B USD")

    return MissionState(
        destination=state.destination,
        mission_type=state.mission_type,
        crew_size=state.crew_size,
        special_requirements=state.special_requirements,
        mission_profile=state.mission_profile,
        risk_assessment=risk,
    )


# ─────────────────────────────────────────────
# Node 4 — Report Generator (Output Node)
# ─────────────────────────────────────────────

def node_report_generator(state: MissionState) -> MissionState:
    """
    Node 4: Assembles the final mission report and exports to JSON + Excel.
    One additional LLM call for the executive summary (bonus).
    """
    print(f"\n[Node 4] Generating final mission report...")

    profile = state.mission_profile
    risk = state.risk_assessment
    llm = get_llm(temperature=0.5)

    # Generate executive summary
    summary_prompt = PROMPT_REPORT_INTRO.format(
        mission_name=profile.mission_name,
        destination=profile.destination,
        mission_type=profile.mission_type,
        duration_days=profile.duration_days,
        crew_size=profile.crew_size,
        risk_level=risk.overall_risk_level,
        success_probability=risk.success_probability,
    )
    messages = [
        SystemMessage(content=SYSTEM_REPORT_GENERATOR),
        HumanMessage(content=summary_prompt),
    ]
    summary_response = llm.invoke(messages)
    executive_summary = summary_response.content.strip()

    # ── Build report dict ──
    report = {
        "generated_at": datetime.now().isoformat(),
        "executive_summary": executive_summary,
        "mission_profile": profile.model_dump(),
        "risk_assessment": risk.model_dump(),
    }

    # ── Export JSON ──
    json_path = f"mission_report_{profile.mission_name.replace(' ', '_')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"  JSON saved      : {json_path}")

    # ── Export Excel ──
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter

        wb = openpyxl.Workbook()

        # ── Sheet 1: Mission Overview ──
        ws1 = wb.active
        ws1.title = "Mission Overview"

        header_fill = PatternFill("solid", fgColor="1A1A2E")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        accent_fill = PatternFill("solid", fgColor="16213E")
        accent_font = Font(color="E0E0E0", size=10)

        def write_header(ws, row, text):
            ws.merge_cells(f"A{row}:C{row}")
            cell = ws.cell(row=row, column=1, value=text)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        def write_row(ws, row, label, value):
            ws.cell(row=row, column=1, value=label).font = Font(bold=True, size=10)
            ws.cell(row=row, column=2, value=str(value)).font = Font(size=10)

        write_header(ws1, 1, f"🚀 SPACE MISSION REPORT — {profile.mission_name.upper()}")
        write_row(ws1, 2, "Executive Summary", executive_summary)
        ws1.merge_cells("B2:C2")
        ws1["B2"].alignment = Alignment(wrap_text=True)
        ws1.row_dimensions[2].height = 60

        write_header(ws1, 4, "MISSION PROFILE")
        rows = [
            ("Mission Name", profile.mission_name),
            ("Destination", profile.destination),
            ("Mission Type", profile.mission_type),
            ("Crew Size", profile.crew_size),
            ("Duration (days)", profile.duration_days),
            ("Delta-v Budget (km/s)", profile.delta_v_budget_km_s),
            ("Launch Window Year", profile.launch_window_year),
            ("Description", profile.mission_description),
        ]
        for i, (label, value) in enumerate(rows, start=5):
            write_row(ws1, i, label, value)

        write_header(ws1, 14, "TECHNOLOGIES REQUIRED")
        for i, tech in enumerate(profile.technologies_required, start=15):
            ws1.cell(row=i, column=1, value=f"• {tech}").font = Font(size=10)

        write_header(ws1, 15 + len(profile.technologies_required), "PRIMARY OBJECTIVES")
        for i, obj in enumerate(profile.primary_objectives, start=16 + len(profile.technologies_required)):
            ws1.cell(row=i, column=1, value=f"• {obj}").font = Font(size=10)

        ws1.column_dimensions["A"].width = 28
        ws1.column_dimensions["B"].width = 55
        ws1.column_dimensions["C"].width = 20

        # ── Sheet 2: Risk Assessment ──
        ws2 = wb.create_sheet("Risk Assessment")

        write_header(ws2, 1, "RISK ASSESSMENT")
        risk_rows = [
            ("Overall Risk Level", risk.overall_risk_level),
            ("Radiation Risk", risk.radiation_risk),
            ("Success Probability", f"{risk.success_probability}%"),
            ("Estimated Cost", f"${risk.estimated_cost_billion_usd}B USD"),
            ("Go / No-Go", risk.go_no_go),
            ("Justification", risk.go_no_go_justification),
        ]
        for i, (label, value) in enumerate(risk_rows, start=2):
            write_row(ws2, i, label, value)

        write_header(ws2, 9, "TOP RISKS")
        ws2.cell(row=10, column=1, value="Risk Name").font = Font(bold=True, size=10)
        ws2.cell(row=10, column=2, value="Likelihood (1-5)").font = Font(bold=True, size=10)
        ws2.cell(row=10, column=3, value="Impact (1-5)").font = Font(bold=True, size=10)
        ws2.cell(row=10, column=4, value="Mitigation Strategy").font = Font(bold=True, size=10)

        for i, r in enumerate(risk.top_risks, start=11):
            ws2.cell(row=i, column=1, value=r.risk_name).font = Font(size=10)
            ws2.cell(row=i, column=2, value=r.likelihood).font = Font(size=10)
            ws2.cell(row=i, column=3, value=r.impact).font = Font(size=10)
            ws2.cell(row=i, column=4, value=r.mitigation).font = Font(size=10)

        ws2.column_dimensions["A"].width = 28
        ws2.column_dimensions["B"].width = 18
        ws2.column_dimensions["C"].width = 14
        ws2.column_dimensions["D"].width = 55

        # ── Sheet 3: Mission Phases ──
        ws3 = wb.create_sheet("Mission Phases")
        write_header(ws3, 1, "MISSION PHASES")
        ws3.cell(row=2, column=1, value="Phase").font = Font(bold=True, size=10)
        ws3.cell(row=2, column=2, value="Duration (days)").font = Font(bold=True, size=10)
        ws3.cell(row=2, column=3, value="Description").font = Font(bold=True, size=10)

        for i, phase in enumerate(profile.phases, start=3):
            ws3.cell(row=i, column=1, value=phase.name).font = Font(size=10)
            ws3.cell(row=i, column=2, value=phase.duration_days).font = Font(size=10)
            ws3.cell(row=i, column=3, value=phase.description).font = Font(size=10)

        ws3.column_dimensions["A"].width = 30
        ws3.column_dimensions["B"].width = 16
        ws3.column_dimensions["C"].width = 60

        xlsx_path = f"mission_report_{profile.mission_name.replace(' ', '_')}.xlsx"
        wb.save(xlsx_path)
        print(f"  Excel saved     : {xlsx_path}")

    except ImportError:
        print("  (openpyxl not installed — skipping Excel export)")
        xlsx_path = ""

    return MissionState(
        destination=state.destination,
        mission_type=state.mission_type,
        crew_size=state.crew_size,
        special_requirements=state.special_requirements,
        mission_profile=state.mission_profile,
        risk_assessment=state.risk_assessment,
        executive_summary=executive_summary,
        report_path=json_path,
    )


# ─────────────────────────────────────────────
# Build the LangGraph Pipeline
# ─────────────────────────────────────────────

def build_pipeline() -> StateGraph:
    graph = StateGraph(MissionState)

    graph.add_node("input_validator", node_input_validator)
    graph.add_node("mission_architect", node_mission_architect)
    graph.add_node("risk_analyzer", node_risk_analyzer)
    graph.add_node("report_generator", node_report_generator)

    graph.set_entry_point("input_validator")
    graph.add_edge("input_validator", "mission_architect")
    graph.add_edge("mission_architect", "risk_analyzer")
    graph.add_edge("risk_analyzer", "report_generator")
    graph.add_edge("report_generator", END)

    return graph.compile()


# ─────────────────────────────────────────────
# Main — Example Mission Inputs
# ─────────────────────────────────────────────

if __name__ == "__main__":
    pipeline = build_pipeline()

    # ── Example 1: Mars crewed mission ──
    print("=" * 60)
    print("SPACE MISSION PLANNER — LangGraph Pipeline")
    print("=" * 60)

    initial_state = MissionState(
        destination="Mars",
        mission_type="crewed",
        crew_size=6,
        special_requirements="ISRU (in-situ resource utilization) for propellant production on Mars surface",
    )

    final_state = pipeline.invoke(initial_state)

    print("\n" + "=" * 60)
    print("MISSION PLANNING COMPLETE")
    print("=" * 60)
    print(f"\nExecutive Summary:\n{final_state['executive_summary']}")
    print(f"\nReport saved to: {final_state['report_path']}")
