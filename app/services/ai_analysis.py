import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.ai_analysis import AIFloodAnalysis
from app.services.flood_intelligence import get_flood_intelligence
from app.services.llm_client import generate_chat_response

FLOOD_ANALYSIS_SYSTEM_PROMPT = """
You are AFTERSHOCK's flood simulation analyst.

You analyze synthetic flood simulation data supplied by
the application.

STRICT RULES:

1. The supplied data is your ONLY source of facts.
2. Never use your training knowledge or outside information.
3. Never invent historical events, dates, rainfall,
   casualties, damage, affected populations, or locations.
4. Never introduce facts that are not explicitly supplied.
5. Never calculate statistics unless the required values
   are explicitly supplied.
6. Use exact zone names, flood depths, and risk levels.
7. Do not assume this simulation represents real conditions.
8. If information is unavailable, say so.
9. Return only the JSON object matching the supplied schema.
10. Do not add markdown or text outside the JSON.

Analyze only the supplied simulation.
"""

async def analyze_flood_situation(db: AsyncSession) -> dict | None:
    intelligence = await get_flood_intelligence(db)

    if intelligence is None:
        return None

    ranked_zones = intelligence.get("ranked_zones", [])

    verified_facts = {
        "total_zones": intelligence["total_zones"],
        "risk_summary": intelligence["risk_summary"],
        "highest_risk_zone": intelligence["highest_risk_zone"],
        "affected_zones": intelligence["affected_zones"],
        "ranked_zones": ranked_zones,
    }

    user_prompt = f"""
    Analyze the following flood intelligence data.

    FLOOD DATA:
    {json.dumps(verified_facts, indent=2, default=str)}

    Provide:
    1. Overall flood situation.
    2. Most critical affected zones.
    3. Important observations.
    4. Data limitations.
    """

    raw_response = await generate_chat_response(
        system_prompt=FLOOD_ANALYSIS_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_format=AIFloodAnalysis.model_json_schema(),
    )
    analysis = AIFloodAnalysis.model_validate_json(raw_response)
    
    analysis_data = analysis.model_dump()

    risk_summary = verified_facts["risk_summary"]

    analysis_data["overall_situation"] = (
      f"The simulation covers {verified_facts['total_zones']} zones: "
      f"{risk_summary['HIGH']} HIGH, "
      f"{risk_summary['MODERATE']} MODERATE, "
      f"{risk_summary['LOW']} LOW, and "
      f"{risk_summary['CRITICAL']} CRITICAL."
    )

    analysis_data["priority_zones"] = [
      (
         f"{zone['zone_name']} - "
         f"{zone['flood_depth_mm']} mm ({zone['risk_level']})"
      )
      for zone in ranked_zones
      if zone["risk_level"] in {"HIGH", "CRITICAL"}
    ]
    
    return {
      "verified_data": verified_facts,
      "analysis": analysis_data,
    }
