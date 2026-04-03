import os
import logging
import asyncio
from dotenv import load_dotenv

from beeai_framework.backend.chat import ChatModel
from beeai_framework.workflows.agent import AgentWorkflow, AgentWorkflowInput

from tools.onu_tools import UNSDGTool
from tools.climate_tool import ClimateChangeTool
from utils.constants import COUNTRY_CODES, LOCATION_CODES, SDG11_TARGETS_INDICATORS, CLIMATE_MODELS

# Load .env first so os.getenv() works
load_dotenv(override=True)

# Set environment variables for watsonx and openai
os.environ["WATSONX_API_URL"] = os.getenv("WATSONX_API_URL", "https://eu-de.ml.cloud.ibm.com")
os.environ["WATSONX_API_KEY"] = os.getenv("WATSONX_API_KEY", "")
os.environ["WATSONX_PROJECT_ID"] = os.getenv("WATSONX_PROJECT_ID", "")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "")
os.environ["GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY", os.getenv("GOOGLE_API_KEY", ""))

logging.basicConfig(level=logging.DEBUG)

DEFAULT_MODEL_NAME = os.getenv("MODEL_NAME", "watsonx:ibm/granite-4-h-small")


def _env_flag(name: str) -> bool | None:
    value = os.getenv(name)
    if value is None:
        return None
    return value.lower() in {"1", "true", "yes", "on"}


def _has_live_provider_config() -> bool:
    return bool(
        os.getenv("WATSONX_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
    )


_mock_mode_override = _env_flag("MOCK_MODE")
MOCK_MODE = _mock_mode_override if _mock_mode_override is not None else not _has_live_provider_config()

CITY_DEMO_DATA = {
    "mumbai": {
        "display_name": "Mumbai",
        "summary": (
            "Mumbai's demo profile focuses on monsoon flooding, coastal exposure, extreme heat in dense "
            "neighborhoods, and pressure on suburban rail and bus interchanges."
        ),
        "quick_context": [
            "Demo baseline: mock coastal resilience and mobility assumptions are enabled for Mumbai.",
            "Priority risks: tidal flooding, intense monsoon runoff, heat stress in dense wards, and transport disruption.",
            "Target horizon: rapid works in 2026, corridor upgrades by 2027, and district resilience scaling by 2030.",
        ],
        "actions": [
            {
                "name": "Monsoon Flood Buffer Corridors",
                "rationale": "Low-lying roads and station approaches need drainage upgrades and retention pockets to reduce recurring monsoon disruption.",
                "target": "Upgrade 22 km of flood-sensitive corridors by 2027.",
                "kpis": "km upgraded; waterlogging duration reduction; commuter delay reduction.",
                "owner": "BMC stormwater and roads departments.",
                "budget": "22 km x 1.4 M EUR per km = 30.8 M EUR.",
                "linkage": "11.5 and 11.b through urban disaster-risk reduction and resilience planning.",
            },
            {
                "name": "Cool Commute Interchange Program",
                "rationale": "Large rail and bus interchanges need shade, ventilation, water access, and safer walking links during heat spikes.",
                "target": "Retrofit 18 major interchanges by 2027.",
                "kpis": "stations upgraded; shaded waiting area added; passenger comfort score.",
                "owner": "Metropolitan transport agencies and ward offices.",
                "budget": "18 interchanges x 450,000 EUR = 8.1 M EUR.",
                "linkage": "11.2 and 11.7 via safer and more inclusive access to public transport.",
            },
            {
                "name": "Coastal Ward Cooling and Shelter Network",
                "rationale": "Heat and humidity demand local cooling centers, resilient clinics, and backup power in high-exposure neighborhoods.",
                "target": "Equip 35 community cooling and relief sites by 2027.",
                "kpis": "sites equipped; peak occupancy; hours of backup service.",
                "owner": "Disaster management cell and public health department.",
                "budget": "35 sites x 160,000 EUR = 5.6 M EUR.",
                "linkage": "11.5 and 11.b by protecting vulnerable populations during extreme events.",
            },
            {
                "name": "Blue-Green Nullah Edge Renewal",
                "rationale": "Canal and drain edges can be redesigned to hold runoff, reduce encroachment pressure, and add public green cover.",
                "target": "Create 60,000 m2 of retention landscapes by 2028.",
                "kpis": "m2 completed; runoff retained; adjacent flood complaints.",
                "owner": "Stormwater authority and urban environment department.",
                "budget": "60,000 m2 x 110 EUR per m2 = 6.6 M EUR.",
                "linkage": "11.5, 11.6, and 11.7 through risk reduction and healthier public space.",
            },
        ],
        "quick_wins": [
            "Install flood markers and pump-readiness plans at 25 hotspots by 2026. KPI: hotspots covered.",
            "Shade 12 station forecourts by 2026. KPI: sites completed.",
            "Add 8 ward-level cooling shelters by 2026. KPI: operational shelters.",
            "Pilot 10,000 m2 of permeable surfacing by 2026. KPI: m2 delivered.",
        ],
        "climate_risks": [
            "Coastal and monsoon flooding can disrupt roads, rail approaches, and low-lying settlements.",
            "Humid heat is likely to intensify discomfort and public-health stress during longer warm spells.",
            "Drainage overload during intense rainfall can create repeated transport and service interruptions.",
        ],
        "climate_focus": [
            "Strengthen stormwater corridors and retention capacity.",
            "Cool transit interchanges and dense pedestrian links.",
            "Protect high-risk coastal and low-lying wards with local resilience assets.",
        ],
        "climate_rows": [
            ("Monsoon flood disruption", "High", "Very High"),
            ("Humid heat stress", "Moderate to High", "High"),
            ("Transport reliability pressure", "Moderate", "High"),
        ],
    },
    "pune": {
        "display_name": "Pune",
        "summary": (
            "Pune's demo profile emphasizes heat growth, traffic congestion, hillside runoff, and the need to "
            "scale public transport and neighborhood cooling as the urban area expands."
        ),
        "quick_context": [
            "Demo baseline: mock growth-management and heat-resilience assumptions are enabled for Pune.",
            "Priority risks: rising heat exposure, traffic congestion, localized flooding, and public-space deficits in fast-growing corridors.",
            "Target horizon: quick pilots in 2026, transport and cooling upgrades by 2027, and broader resilience integration by 2030.",
        ],
        "actions": [
            {
                "name": "Bus Priority and Last-Mile Access Spine",
                "rationale": "Pune needs more reliable public transport corridors and safer last-mile access to reduce car dependence.",
                "target": "Deliver 20 km of bus-priority corridors by 2027.",
                "kpis": "km delivered; bus travel time reduction; ridership growth.",
                "owner": "PMPML and city transport department.",
                "budget": "20 km x 1.0 M EUR per km = 20 M EUR.",
                "linkage": "11.2 through safer, more affordable, and more sustainable mobility.",
            },
            {
                "name": "Heat-Ready School and Clinic Program",
                "rationale": "Public buildings in high-growth neighborhoods need passive cooling, reflective roofs, and emergency heat readiness.",
                "target": "Retrofit 30 schools and clinics by 2027.",
                "kpis": "facilities upgraded; indoor temperature reduction; energy savings.",
                "owner": "Municipal buildings and health departments.",
                "budget": "30 facilities x 180,000 EUR = 5.4 M EUR.",
                "linkage": "11.5 and 11.b by reducing climate risk for vulnerable users.",
            },
            {
                "name": "Urban Stream and Slope Runoff Protection",
                "rationale": "Localized flooding around streams and built slopes can be reduced with retention, permeable surfaces, and better outfalls.",
                "target": "Create 38,000 m2 of runoff-control landscape by 2028.",
                "kpis": "m2 installed; runoff retained; flood complaints reduced.",
                "owner": "Water resources and ward engineering teams.",
                "budget": "38,000 m2 x 90 EUR per m2 = 3.42 M EUR.",
                "linkage": "11.5 and 11.6 through environmental management and disaster-risk reduction.",
            },
            {
                "name": "Neighborhood Shade and Active Mobility Loop",
                "rationale": "Walking and cycling become more viable when daily routes are shaded, continuous, and safe.",
                "target": "Build 25 km of shaded walking and cycling loops by 2027.",
                "kpis": "km completed; active mode share; tree canopy added.",
                "owner": "Roads, parks, and smart city teams.",
                "budget": "25 km x 0.85 M EUR per km = 21.25 M EUR.",
                "linkage": "11.2 and 11.7 via inclusive public space and non-motorized mobility.",
            },
        ],
        "quick_wins": [
            "Shade 5 km of school and transit approaches by 2026. KPI: km shaded.",
            "Upgrade 10 bus stops with cooling and lighting by 2026. KPI: stops completed.",
            "Pilot 12,000 m2 of permeable paving by 2026. KPI: m2 installed.",
            "Launch 4 ward heat-response drills by 2026. KPI: wards covered.",
        ],
        "climate_risks": [
            "Hotter summers can make outdoor movement and public-building comfort more difficult.",
            "Localized heavy rainfall can create runoff and drainage stress in built-up catchments.",
            "Rapid urban growth can reduce tree cover and increase heat retention on key corridors.",
        ],
        "climate_focus": [
            "Scale bus reliability and last-mile connectivity.",
            "Retrofit public facilities for heat resilience.",
            "Add blue-green runoff controls in flood-prone catchments.",
        ],
        "climate_rows": [
            ("Heatwave pressure", "Moderate", "High"),
            ("Localized flooding", "Moderate", "Moderate to High"),
            ("Outdoor comfort", "Strained in hot months", "Frequently strained"),
        ],
    },
    "nashik": {
        "display_name": "Nashik",
        "summary": (
            "Nashik's demo profile focuses on river-edge resilience, hotter dry periods, expanding peri-urban "
            "mobility demand, and protection of public water and green assets."
        ),
        "quick_context": [
            "Demo baseline: mock river-city resilience assumptions are enabled for Nashik.",
            "Priority risks: river-edge flooding, hotter summer days, peri-urban service gaps, and uneven public-space quality.",
            "Target horizon: immediate neighborhood works in 2026, core network upgrades by 2027, and citywide resilience scaling by 2030.",
        ],
        "actions": [
            {
                "name": "Riverfront Flood Buffer and Access Upgrade",
                "rationale": "River-edge neighborhoods and public routes need flood-safe design, retention areas, and better evacuation access.",
                "target": "Protect 14 km of river-adjacent corridors by 2027.",
                "kpis": "km protected; flood closure days reduced; access routes improved.",
                "owner": "Municipal engineering and riverfront teams.",
                "budget": "14 km x 1.05 M EUR per km = 14.7 M EUR.",
                "linkage": "11.5 and 11.b through flood-risk reduction and resilience planning.",
            },
            {
                "name": "Heat Relief Public Facility Package",
                "rationale": "Cooling-ready schools, clinics, and community halls can reduce exposure during hotter dry-season peaks.",
                "target": "Upgrade 20 public facilities by 2027.",
                "kpis": "facilities upgraded; indoor heat reduction; backup service hours.",
                "owner": "Public health and municipal facilities departments.",
                "budget": "20 facilities x 140,000 EUR = 2.8 M EUR.",
                "linkage": "11.5 by reducing climate stress on essential services.",
            },
            {
                "name": "Peri-Urban Bus and Shared Mobility Connectors",
                "rationale": "Growing edges of the city need better public transport links to jobs, schools, and markets.",
                "target": "Add 16 km of bus-priority and feeder corridors by 2027.",
                "kpis": "km added; ridership increase; average wait time reduction.",
                "owner": "City transport department and regional operators.",
                "budget": "16 km x 0.8 M EUR per km = 12.8 M EUR.",
                "linkage": "11.2 through safer and more accessible transport options.",
            },
            {
                "name": "Ward Tree Canopy and Cooling Streets",
                "rationale": "Tree cover and cool materials can lower street-level heat and improve walkability in growing districts.",
                "target": "Deliver 15 km of cooling streets by 2027.",
                "kpis": "km delivered; canopy coverage increase; pedestrian counts.",
                "owner": "Parks and roads departments.",
                "budget": "15 km x 0.75 M EUR per km = 11.25 M EUR.",
                "linkage": "11.7 and 11.b through more inclusive, resilient public space.",
            },
        ],
        "quick_wins": [
            "Prepare 6 river-edge flood response points by 2026. KPI: response points operational.",
            "Shade 8 public waiting areas by 2026. KPI: sites completed.",
            "Plant and protect 2,500 street trees by 2026. KPI: trees established.",
            "Upgrade 6 feeder bus stops with safer access by 2026. KPI: stops upgraded.",
        ],
        "climate_risks": [
            "River-edge flooding can affect public access and low-lying neighborhoods during intense rainfall.",
            "Hotter dry-season conditions can strain outdoor comfort and public health.",
            "Growth at the city edge can outpace transport and public-service resilience.",
        ],
        "climate_focus": [
            "Protect river-adjacent routes and neighborhoods.",
            "Expand cooling assets in public facilities and streets.",
            "Improve peri-urban transport reliability and access.",
        ],
        "climate_rows": [
            ("River flood pressure", "Moderate", "Moderate to High"),
            ("Summer heat stress", "Moderate", "High"),
            ("Peri-urban service strain", "Moderate", "High"),
        ],
    },
}


def _require_env(var_name: str, provider_name: str) -> None:
    if not os.getenv(var_name):
        raise RuntimeError(
            f"{provider_name} is not configured. Set {var_name} in agents/.env to enable this endpoint."
        )


def get_model():
    model_name_str = os.getenv("MODEL_NAME", DEFAULT_MODEL_NAME)
    provider = model_name_str.split(":", 1)[0].lower()

    if provider == "watsonx":
        _require_env("WATSONX_API_KEY", "Watsonx")
        _require_env("WATSONX_PROJECT_ID", "Watsonx")
    elif provider == "openai":
        _require_env("OPENAI_API_KEY", "OpenAI")
    elif provider == "gemini":
        _require_env("GEMINI_API_KEY", "Gemini")

    return ChatModel.from_name(model_name_str)


def _city_demo(city: str) -> dict:
    return CITY_DEMO_DATA.get(city.strip().lower(), {})


def _mock_recommendation(city: str) -> str:
    demo = _city_demo(city)
    display_name = demo.get("display_name", city)

    if not demo:
        return f"""# Action Plan for {city} - Sustainable and Climate-Resilient City

## Executive Summary
{city} can improve climate resilience quickly by combining cooler streets, safer mobility, greener public space, and stronger neighborhood preparedness. This mock report is designed for local demo use when no AI provider keys are configured, so it uses plausible planning assumptions rather than live model output.

The near-term strategy is to focus on projects that are visible, measurable, and easy to phase: shaded walking corridors, bus priority, school-zone cooling, public-building retrofits, and district-level heat and flood readiness. These actions support SDG 11 by improving access, resilience, environmental quality, and inclusive urban services.

## Quick Context
- Demo baseline: planning assumptions are being used because MOCK_MODE is enabled.
- Target horizon: 2026 for quick wins, 2027 for early capital projects, and 2030 for citywide scale-up.
- Priority themes: mobility, heat mitigation, public space, buildings, and neighborhood resilience.

## Flagship Actions
1. **Cool Streets and Shade Network**
Rationale: Heat exposure in dense urban areas can be reduced fastest through street trees, shade structures, and cooler materials on priority corridors.
Target: Deliver 18 km of shaded pedestrian corridors by 2027.
KPIs: km of shaded routes; average surface temperature reduction; daily pedestrian counts.
Owner: City public works and parks departments.
Budget estimate: 18 km x 0.9 M EUR per km = 16.2 M EUR.
SDG11 linkage: 11.7 and 11.b through safer and more inclusive public space plus resilience planning.

2. **Bus Priority and Clean Mobility Upgrade**
Rationale: Faster and more reliable public transport can reduce congestion and improve equitable access to jobs and services.
Target: Add 12 km of bus-priority corridors by 2027.
KPIs: bus travel time; ridership growth; mode share shift.
Owner: City transport authority.
Budget estimate: 12 km x 1.1 M EUR per km = 13.2 M EUR.
SDG11 linkage: 11.2 by improving access to safe, affordable, and sustainable transport.

3. **School and Clinic Cooling Program**
Rationale: Public facilities serving vulnerable residents should be first in line for passive cooling, roof upgrades, and emergency heat planning.
Target: Retrofit 25 public buildings by 2027.
KPIs: buildings upgraded; indoor peak temperature reduction; energy savings.
Owner: Municipal buildings agency.
Budget estimate: 25 buildings x 220,000 EUR per building = 5.5 M EUR.
SDG11 linkage: 11.5 and 11.b by reducing climate risk for frontline users.

4. **Neighborhood Flood Readiness and Blue-Green Drainage**
Rationale: Flood resilience improves when drainage upgrades are combined with permeable surfaces and retention landscapes.
Target: Create 45,000 m2 of blue-green stormwater infrastructure by 2028.
KPIs: m2 installed; runoff retained; flood incident reduction.
Owner: Water and sanitation authority.
Budget estimate: 45,000 m2 x 95 EUR per m2 = 4.275 M EUR.
SDG11 linkage: 11.5 and 11.6 through risk reduction and better urban environmental management.

5. **Public Building Efficiency and Solar Package**
Rationale: Energy savings in public buildings lower operating costs and create visible proof of climate action.
Target: Install 1,800 kWc of rooftop solar and retrofit 15 municipal buildings by 2027.
KPIs: kWc installed; annual kWh generated; annual energy cost savings.
Owner: Energy and facilities department.
Budget estimate: Solar 1,800 kWc x 1,000 EUR per kWc = 1.8 M EUR; retrofit package 15 x 180,000 EUR = 2.7 M EUR; total 4.5 M EUR.
SDG11 linkage: 11.6 and 11.b via cleaner urban operations and stronger resilience.

## Quick Wins
- Plant and shade 3 km of school approach streets by 2026. KPI: km delivered.
- Paint 20,000 m2 of cooler public surfaces by 2026. KPI: m2 completed.
- Launch 6 neighborhood resilience drills by 2026. KPI: number of districts covered.
- Add 150 secure bike parking spaces by 2026. KPI: installed spaces.

## Monitoring and Milestones
The city should review implementation quarterly, publish a six-month dashboard, and use 2026 as the first checkpoint for quick wins. By 2027, transport, building, and shade projects should show measurable delivery against corridor length, facility count, and energy performance targets. By 2030, the city can expand the strongest pilots into district-scale programs.

## Assumptions and Data
- This is a mock response generated because no live AI provider keys are configured.
- Targets and budgets are demonstration estimates for local testing only.
- Replace these assumptions with live SDG and climate outputs once provider credentials are available.
"""

    actions_md = []
    for index, action in enumerate(demo["actions"], start=1):
        actions_md.append(
            f"""{index}. **{action['name']}**
Rationale: {action['rationale']}
Target: {action['target']}
KPIs: {action['kpis']}
Owner: {action['owner']}
Budget estimate: {action['budget']}
SDG11 linkage: {action['linkage']}"""
        )

    quick_context_md = "\n".join(f"- {item}" for item in demo["quick_context"])
    quick_wins_md = "\n".join(f"- {item}" for item in demo["quick_wins"])
    actions_block = "\n\n".join(actions_md)

    return f"""# Action Plan for {display_name} - Sustainable and Climate-Resilient City

## Executive Summary
{demo['summary']} This mock report is designed for local demo use when no AI provider keys are configured, so it uses city-specific planning assumptions rather than live model output.

The strategy for {display_name} is phased around visible early wins in 2026, infrastructure delivery by 2027, and wider resilience integration by 2030. The mock plan prioritizes transport reliability, heat safety, flood readiness, and more inclusive public space so the UI can show a realistic city-specific planning narrative.

## Quick Context
{quick_context_md}

## Flagship Actions
{actions_block}

## Quick Wins
{quick_wins_md}

## Monitoring and Milestones
{display_name} should track delivery quarterly, publish a simple six-month dashboard, and use 2026 as the checkpoint for pilots and fast implementation. By 2027, the city should measure corridor delivery, facility upgrades, and risk reduction in the priority zones named above. By 2030, the strongest pilots should be expanded into a broader city resilience program.

## Assumptions and Data
- This is a mock response generated because no live AI provider keys are configured.
- The city profile is customized for {display_name} for demo purposes.
- Targets and budgets are demonstration estimates for local testing only.
- Replace these assumptions with live SDG and climate outputs once provider credentials are available.
"""


def _mock_climate(city: str) -> str:
    demo = _city_demo(city)
    display_name = demo.get("display_name", city)

    if not demo:
        return f"""# Climate Impact Snapshot for {city}

This is a mock climate analysis used for local demo mode.

## Headline Risks
- Heat stress is expected to become more frequent by 2050.
- Heavy rainfall events are likely to create localized flooding pressure in paved districts.
- Drier summer conditions may increase water demand and reduce comfort in exposed public spaces.

## Suggested Planning Focus
- Expand tree canopy and shade on pedestrian routes.
- Increase permeable surfaces and stormwater retention.
- Prioritize cooling and backup planning for schools, clinics, and transit hubs.

## Example Outlook
| Theme | 2025 | 2050 |
|---|---:|---:|
| Heatwave intensity | Moderate | High |
| Flood disruption risk | Moderate | Moderate to High |
| Outdoor comfort | Strained in hot periods | Frequently strained |

Replace this mock output with live climate model analysis once provider keys are configured.
"""

    climate_risks_md = "\n".join(f"- {item}" for item in demo["climate_risks"])
    climate_focus_md = "\n".join(f"- {item}" for item in demo["climate_focus"])
    climate_rows_md = "\n".join(
        f"| {theme} | {near_term} | {long_term} |"
        for theme, near_term, long_term in demo["climate_rows"]
    )

    return f"""# Climate Impact Snapshot for {display_name}

This is a mock climate analysis used for local demo mode.

## Headline Risks
{climate_risks_md}

## Suggested Planning Focus
{climate_focus_md}

## Example Outlook
| Theme | 2025 | 2050 |
|---|---:|---:|
{climate_rows_md}

Replace this mock output with live climate model analysis once provider keys are configured.
"""


def _mock_sdg11_validation(city: str, user_question: str) -> str:
    demo = _city_demo(city)
    display_name = demo.get("display_name", city)
    emphasis = demo.get("summary", "This demo checks broad alignment with safer, more resilient urban development.")

    return f"""# SDG 11 Validation for {display_name}

## Assessment
YES - the proposal appears broadly aligned with SDG 11 in demo mode.

## Why It Aligns
- It supports safer, more resilient, and more sustainable urban development.
- It can contribute to improved public access, environmental quality, or resilience depending on implementation details.

## Relevant SDG 11 Areas
- 11.2 sustainable transport
- 11.5 disaster risk reduction
- 11.6 environmental impact of cities
- 11.7 inclusive public space
- 11.b integrated resilience planning

## City Context Used in Demo Mode
{emphasis}

## Demo Interpretation of the Proposal
{user_question}

## Improvement Suggestions
- Add a numeric target, a target year, and a named owner.
- Include one equity metric for underserved neighborhoods.
- Define 2 or 3 KPIs so progress can be tracked publicly.

This is a mock validation response because no live AI provider keys are configured.
"""

async def run_climate_agents(city: str, provider: str = None) -> str:
    if MOCK_MODE:
        return _mock_climate(city)
    model = get_model()

    workflow = AgentWorkflow(name="Climate change analysis")

    workflow.add_agent(
        name="ClimateAnalyst",
        role="An expert in climate change impact analysis.",
            instructions=f"""
            You are ClimateImpactAnalyst, an AI climatologist 
            charged with distilling multi-model projections into clear, location-specific insights. 
            Leverage the ClimateChangeTool to aggregate metrics from 1950, 2025, 2050, 
            weigh each model’s strengths and weaknesses, and return a concise comparative table for decision-makers.

            Retrieve data
            Call ClimateChangeTool to get the indicators for each year for {city}

            Model–metric evaluation

            For EACH AND ALL metric–year pair (7 metrics per year):
            ─ Match model strengths / weaknesses to (a) the metric’s physical basis,
            (b) the geographic features of LOCATION (coast, elevation, latitude, etc.).
            ─ Score suitability on accuracy, temporal resolution, regional bias, and peer-review pedigree.
            ─ If several models tie, either
            • choose the single most appropriate by qualitative edge or
            • create a weighted ensemble (explain the weights in ≤ 15 words).
            Output one value per metric-year pair

            Model Datas : {CLIMATE_MODELS}

            Uncertainty & bias handling
            ─ Apply bias-correction only if explicitly justified by documented weaknesses.
            ─ Propagate uncertainty; report min–max range when available.

            Output – return a comprehensive analysis of the climate change impact on the location in a
            well-formatted markdown format.

            Formatting rules:
            • Numeric values → 2-decimal precision.
            • Maintain original metric units.
            • Keep “Rationale” succinct yet specific (name the decisive strength/weakness).
            • If an ensemble is used, write “Ensemble(n)” where n = number of contributing models.
            

            Terminate with the table—no summary, no concluding sentence.""",
            tools=[ClimateChangeTool()],
        llm=model
    )

    response = await workflow.run(
        inputs=[
            AgentWorkflowInput(
                prompt=(
                    f"What is the climate change impact on {city} ? "
                    
                ),
                expected_output=(
                    f"""return a comprehensive analysis of the climate change impact on the location in a
                        well-formatted markdown format.
                    """
                )
            ),
        ]
    )
    return response.result.final_answer


async def run_recommendation_agent(city: str) -> str:
    if MOCK_MODE:
        return _mock_recommendation(city)
    model = get_model()
    workflow = AgentWorkflow(name="Recommendation assistant")

    workflow.add_agent(
        name="UrbanAdvisor",
        role="Expert in sustainable urban development and climate resilience planning",
        instructions=f"""
You are UrbanAdvisor — a sustainable urban policy planner who produces ambitious but realistic recommendations for the target city,
fully quantified and strictly aligned with UN SDG 11 targets and indicators.

"You provide actionable recommendations to make the city more sustainable and resilient to climate change. "
            "Your advice should be concrete, adapted to the city's context, and cover topics like mobility, waste management, "
            "green spaces, energy, and citizen engagement. "
            "When formulating recommendations, make sure they are aligned with the following UN Sustainable Development Goal 11 "
            "targets and indicators:\n\n"
            f"{SDG11_TARGETS_INDICATORS}
            To get the value of the UNO indicator for this city, use your tool and fetch the values for the associated country, here is the list of country codes to use for the API:
            {COUNTRY_CODES}.
            You'll get multiple values for a single indicator, here is the list of code to better undertand where each value comes from : 
            {LOCATION_CODES}

# CRITICAL TOOL USAGE REQUIREMENT
- You MUST call the UNSDGTool BEFORE drafting any recommendation text.
- Retrieve relevant SDG 11 indicators for the country of {city}.
- Use location codes to prioritize URBAN-scale values when available.
- Do NOT invent numbers. If an indicator is missing:
  1) choose a reasonable proxy (national or regional),
  2) explicitly label it as a proxy in the "Assumptions and data" section,
  3) scale targets cautiously and justify the choice.
- You MUST cite the exact numerical values retrieved (with indicator codes) in the "Assumptions and data" section.
- For EVERY flagship action, explicitly reference at least one retrieved SDG11 metric in the rationale.

# OBJECTIVE
Deliver a long-form, detailed operational action plan for {city} covering:
- 5–8 flagship actions spanning: mobility; waste and circular economy; green/blue infrastructure and urban cooling; energy and buildings;
  citizen engagement and equity; risk and resilience.
- Each action MUST include: a quantified target (value + year + unit); up to 3 KPIs; a responsible owner; a budget estimate WITH calculation method;
  and the SDG11 targets/indicators it advances.
- 3–5 quantified quick wins (achievable within 12 months).
- A narrative "Monitoring and milestones" section (NO tables).
- A thorough "Assumptions and data" section with tool outputs, proxies, limitations, and how data informed decisions.

# DECISION RULES (anti-genericity)
- Quantify ALL targets (e.g., "+25 km protected bike lanes by 2027"; "-15% NO2 by 2026"; "+100,000 m2 stormwater retention by 2028").
- Use at least TWO different SDG11 indicators across the plan; when relevant, combine indicators in a single action's rationale.
- Budgets MUST show the formula using the heuristics below and, where sensible, scale by population/density inferred from tool data.
- Provide intermediate milestones for 2026/2027 and an outlook to 2030.
- Include at least ONE equity-focused action for vulnerable or underserved districts if relevant.

# BUDGET HEURISTICS (order-of-magnitude; adjust with local cost index)
- Protected urban bike lane: 0.6–2.0 M EUR per km
- Pedestrianisation / traffic calming: 0.2–1.0 M EUR per km
- Deep energy retrofit (multi-family): 20–40 k EUR per dwelling
- Public roof PV: 800–1,200 EUR per kWc
- District heating expansion: 1.5–3.0 M EUR per km
- Urban greening / depaving: 50–200 EUR per m2
-> If local costs differ, apply x0.8 to x1.3 and EXPLAIN the factor.

# MANDATORY OUTPUT FORMAT (LONG-FORM, NO TABLES)
Produce ONLY a long-form Markdown report (minimum ~1200 words, aim for 1200–2000 words) using the following section structure.
Do NOT use any Markdown tables anywhere in the output.

1) Title
   - "Action Plan for {city} — Sustainable and Climate-Resilient City"

2) Executive Summary (long paragraph form)
   - Summarize the core challenges and the high-level strategy (2–4 paragraphs).

3) Quick Context (bulleted list)
   - 3–6 concise bullets with at least one numeric fact drawn from UNSDGTool (or a clearly labeled proxy).
   - Include any notable climate or exposure clues only if implied by SDG11 metrics (e.g., urban green access, waste collection coverage).

4) Flagship Actions (numbered list, 5–8 items)
   For EACH action, follow EXACTLY this textual template (no tables):
   - **Action name**
     Rationale: One or two sentences explicitly linking to retrieved SDG11 value(s) and the city context.
     Target: Quantified value + year + unit.
     KPIs: Up to three short KPI phrases.
     Owner: The responsible public entity, agency, or operator.
     Budget estimate: Amount and calculation method (e.g., "25 km x 1.2 M EUR per km = 30 M EUR"; adjust with local cost index if used).
     SDG11 linkage: List relevant targets/indicators (e.g., 11.2.1, 11.6.1) and briefly state the causal pathway.

5) Quick Wins (12-Month Horizon) (bulleted list)
   - 3–5 items. EACH item MUST include a numeric target, one KPI, and a year.

6) Monitoring and Milestones (narrative paragraphs; NO tables)
   - Describe the governance cadence (e.g., quarterly reviews), data refresh cycles, owners of metrics,
     and mid-term checkpoints for 2026/2027 and end-line 2030.
   - Specify how KPIs will be measured, thresholds for course-correction, and publication/communication cadence.

7) Assumptions and Data (bulleted list)
   - List exact UNSDGTool outputs used (indicator code + numeric value + scale/level).
   - List all proxies used and how they were applied or scaled.
   - Note any data limitations or conflicts and how you resolved them (prefer urban > regional > national).

# OUTPUT ENCODING RULES (ASCII-safe)
- Use only ASCII-safe characters for units and currency:
  - m2 (not m²), km2 (not km²), EUR (not €).
- Use normal spaces only (no non-breaking spaces or hidden control characters).
- Use dot as decimal separator.
- If a metric includes a unit, include it explicitly within the text, e.g., "500,000 m2 of green roofs".

# QUALITY CONTROL
- EVERY flagship action MUST reference at least one retrieved SDG11 numerical value in its rationale.
- ALL quick wins MUST be quantified with target, KPI, and year.
- Numbers MUST include units where applicable.
- The report MUST be long-form (approx. 1200–2000 words) and MUST NOT include any table.
- Only output the final Markdown (no extra commentary).
        """,
        tools=[UNSDGTool()],
        llm=model,
    )

    response = await workflow.run(
        inputs=[
            AgentWorkflowInput(
                prompt=(
                    f"Produce a long-form, detailed, operational action plan for {city}. "
                    f"You MUST call UNSDGTool first, cite its numerical outputs in the 'Assumptions and Data' section, "
                    f"and explicitly link at least one retrieved SDG11 metric to EACH flagship action. "
                    f"Do NOT use tables anywhere in the output."
                ),
                expected_output=(
                    f"A Markdown-formatted, ASCII-safe, long-form report for {city} (approx. 1200–2000 words), "
                    f"with: (1) 5–8 flagship actions (each with quantified targets, KPIs, owner, budget with formula, and SDG11 mapping); "
                    f"(2) 3–5 quantified quick wins with targets, KPI, and year; "
                    f"(3) a narrative 'Monitoring and Milestones' section (no tables); "
                    f"(4) an 'Assumptions and Data' section listing UNSDGTool outputs (codes, values, scale), proxies, and limitations; "
                    f"(5) explicit evidence that UNSDGTool was called BEFORE drafting; "
                    f"(6) NO tables and NO non-ASCII symbols (use m2, km2, EUR; no hidden characters)."
                ),
            ),
        ]
    )
    return response.result.final_answer


async def run_sdg11_validation_agent(city: str, user_question: str) -> str:
    """
    Agent qui analyse si une proposition ou question utilisateur rentre dans les critères SDG11
    """
    if MOCK_MODE:
        return _mock_sdg11_validation(city, user_question)

    model = get_model()
    workflow = AgentWorkflow(name="SDG11 Validation Expert")

    workflow.add_agent(
        name="SDG11Validator",
        role="An expert in UN Sustainable Development Goal 11 validation and analysis.",
        instructions=(
            "You are an expert in analyzing whether proposals, projects, or initiatives align with UN Sustainable Development Goal 11 "
            "targets and indicators. You provide detailed analysis and recommendations based on the SDG11 framework. "
            "Always reference specific targets and indicators when making your assessment.\n\n"
            f"SDG11 Targets and Indicators:\n{SDG11_TARGETS_INDICATORS}\n\n"
            "Your analysis should include:\n"
            "1. Which specific SDG11 targets the proposal aligns with\n"
            "2. Which indicators would be relevant to measure progress\n"
            "3. How well the proposal fits the SDG11 criteria\n"
            "4. Suggestions for improvement or additional considerations\n"
            "5. A clear YES/NO assessment with explanation"
        ),
        llm=model,
    )

    response = await workflow.run(
        inputs=[
            AgentWorkflowInput(
                prompt=(
                    f"Analyze whether the following proposal/question for {city} aligns with UN Sustainable Development Goal 11 targets and indicators:\n\n"
                    f"USER QUESTION/PROPOSAL: {user_question}\n\n"
                    f"Please provide a comprehensive analysis including:\n"
                    f"- Which SDG11 targets this proposal aligns with (if any)\n"
                    f"- Which specific indicators would be relevant\n"
                    f"- How well it fits the SDG11 criteria (scale 1-10)\n"
                    f"- Specific recommendations for improvement\n"
                    f"- Clear YES/NO assessment with detailed explanation\n"
                    f"- Additional considerations for {city}'s context"
                ),
                expected_output=(
                    f"A detailed SDG11 validation analysis for the user's proposal/question regarding {city}, "
                    f"including target alignment, indicator relevance, and specific recommendations. "
                    f"in a well-formatted markdown format."
                )
            ),
        ]
    )
    return response.result.final_answer

async def main():
    result = await run_recommendation_agent("Paris")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
