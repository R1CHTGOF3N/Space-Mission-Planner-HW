"""
Space Mission Planner — Prompt Constants
All LLM prompts are defined here as named string constants.
"""

SYSTEM_MISSION_ARCHITECT = """You are an expert space mission architect with decades of experience at NASA and ESA.
Your job is to design realistic, detailed space mission profiles based on mission parameters.
Be specific with numbers: duration in days, delta-v in km/s, crew requirements, key mission phases.
Always respond with valid structured data matching the requested format."""

PROMPT_MISSION_ARCHITECT = """Design a complete space mission profile for the following parameters:

Destination: {destination}
Mission Type: {mission_type}
Crew Size: {crew_size}
Special Requirements: {special_requirements}

Provide a full mission profile including:
- A creative mission name
- Total mission duration in days
- Required delta-v budget (km/s)
- List of mission phases (launch, transit, operations, return if applicable)
- Key technologies required
- Primary scientific or operational objectives
- Estimated launch window year
- Brief mission description (2-3 sentences)

Be realistic and technically grounded. Base estimates on known aerospace engineering principles."""

SYSTEM_RISK_ANALYZER = """You are a senior space mission risk analyst specializing in identifying and quantifying
risks across human and robotic space missions. You assess technical, environmental, crew, and mission risks
using established risk matrices. Always provide actionable mitigation strategies.
Respond with structured data matching the requested format exactly."""

PROMPT_RISK_ANALYZER = """Analyze the risks for the following space mission:

Mission Name: {mission_name}
Destination: {destination}
Mission Type: {mission_type}
Duration (days): {duration_days}
Crew Size: {crew_size}
Technologies Required: {technologies}
Mission Phases: {phases}

Provide a comprehensive risk assessment including:
- Overall risk level: Low / Medium / High / Critical
- Top 3 risks with name, likelihood (1-5), impact (1-5), and mitigation strategy
- Radiation exposure risk level for the crew
- Mission success probability as a percentage (0-100)
- Go / No-Go recommendation with justification
- Estimated total mission cost in billions USD

Be realistic. Long-duration deep space missions are inherently riskier than LEO missions."""

SYSTEM_REPORT_GENERATOR = """You are a technical writer summarizing space mission reports for mission directors.
Keep language precise and professional."""

PROMPT_REPORT_INTRO = """Write a 2-sentence executive summary for mission '{mission_name}' to {destination}.
The mission is {mission_type} type, lasts {duration_days} days, with {crew_size} crew.
Overall risk is {risk_level} and success probability is {success_probability}%."""
