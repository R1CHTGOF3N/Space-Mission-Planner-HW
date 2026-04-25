# 🚀 Space Mission Planner

An automated space mission planning pipeline built with **LangGraph** + **Google Gemini** (or any LLM) + **Pydantic Structured Outputs**.

Given a destination, mission type, and crew size — the system automatically designs a full mission profile, performs a risk assessment, and exports a detailed report.

---

## Pipeline Architecture

```
[Node 1] Input Validator       — normalizes & validates inputs (no LLM)
     ↓
[Node 2] Mission Architect     — LLM Call #1 → MissionProfile (Pydantic)
     ↓
[Node 3] Risk Analyzer         — LLM Call #2 → RiskAssessment (Pydantic)
     ↓
[Node 4] Report Generator      — assembles JSON + Excel report
     ↓
[Output] mission_report.json / mission_report.xlsx
```

---

## Example Output

**Input:**
```python
destination = "Mars"
mission_type = "crewed"
crew_size = 6
special_requirements = "ISRU propellant production on Mars surface"
```

**Mission Profile (LLM Call #1):**
- Mission Name: *Ares Pathfinder I*
- Duration: 900 days
- Delta-v budget: 12.4 km/s
- Phases: Launch → TMI → Mars Orbit → Surface Ops → TEI → Earth Return
- Technologies: Nuclear thermal propulsion, ISRU, closed-loop life support

**Risk Assessment (LLM Call #2):**
- Risk Level: High
- Success Probability: 74%
- Go/No-Go: Conditional Go
- Top Risk: Long-duration radiation exposure (likelihood 4/5, impact 5/5)
- Estimated Cost: $180B USD

---

## Project Structure

```
space_mission_planner/
├── pipeline.py        # Main LangGraph pipeline — 4 nodes
├── models.py          # Pydantic models: MissionProfile, RiskAssessment, MissionState
├── prompts.py         # All LLM prompts as named constants
├── requirements.txt   # Dependencies
└── README.md
```

---

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your API key (free tier available)
export GOOGLE_API_KEY="your-gemini-api-key"
# or: export OPENAI_API_KEY="..." and swap the LLM in pipeline.py

# 3. Run
python pipeline.py
```

---

## Requirements

```
langgraph>=0.2
langchain-google-genai>=1.0
pydantic>=2.0
openpyxl>=3.1
```

Free LLM options: [Google Gemini](https://aistudio.google.com) · [Groq](https://console.groq.com) · [Mistral](https://console.mistral.ai)

---

## Pydantic Models

**MissionProfile** (LLM Call #1 output):
- `mission_name`, `destination`, `mission_type`, `duration_days`
- `delta_v_budget_km_s`, `crew_size`, `launch_window_year`
- `phases: List[MissionPhase]`, `technologies_required: List[str]`
- `primary_objectives: List[str]`, `mission_description`

**RiskAssessment** (LLM Call #2 output):
- `overall_risk_level`, `top_risks: List[RiskEntry]`
- `radiation_risk`, `success_probability`, `go_no_go`
- `go_no_go_justification`, `estimated_cost_billion_usd`

---

## Bonus Features

- ✅ **LangSmith tracing** — wrap node functions with `@traceable` from `langsmith`
- ✅ **Batch mode** — loop over `SAMPLE_MISSIONS` list in `pipeline.py` to process multiple missions
- ✅ **Excel export** — 3-sheet workbook: Mission Overview, Risk Assessment, Mission Phases
- ✅ **Swap LLMs** — change one line to use OpenAI GPT-4o, Groq Llama, or Mistral

---

*Built for CS Assignment 4 — LangGraph Agent Systems*
