import logging
from typing import Dict
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class PricingAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
        self.base_rate = 150.0
    
    async def estimate_pricing(self, requirements: list, scope: str) -> Dict:
        try:
            requirements_text = "\n".join([f"- {req['requirement_text']}" for req in requirements[:20]])
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"pricing_{id(self)}",
                system_message="You are an expert at estimating project costs based on requirements. Analyze complexity, team size needs, and timeline."
            ).with_model(self.model_provider, self.model_name)
            
            user_message = UserMessage(
                text=f"""Estimate project pricing for this RFP:

Scope: {scope}

Requirements:
{requirements_text}

Provide estimates for:
- Complexity factor (1.0 to 3.0)
- Team size needed (number of people)
- Timeline in months
- Hourly rate recommendation

Return ONLY a JSON object:
{{
  "complexity_factor": 1.5,
  "team_size": 5,
  "timeline_months": 6,
  "hourly_rate": 150,
  "reasoning": "brief explanation"
}}
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                estimates = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                estimates = json.loads(response_clean.strip())
            
            complexity = estimates.get('complexity_factor', 1.5)
            team_size = estimates.get('team_size', 5)
            timeline = estimates.get('timeline_months', 6)
            hourly_rate = estimates.get('hourly_rate', self.base_rate)
            
            hours_per_month = 160
            total_hours = team_size * timeline * hours_per_month
            estimated_cost = total_hours * hourly_rate * complexity
            
            return {
                "base_rate": hourly_rate,
                "complexity_factor": complexity,
                "team_size": team_size,
                "timeline_months": timeline,
                "estimated_cost": round(estimated_cost, 2),
                "breakdown_details": estimates.get('reasoning', 'Cost calculated based on team size, complexity, and timeline')
            }
            
        except Exception as e:
            logger.error(f"Error in PricingAgent: {str(e)}")
            return {
                "base_rate": self.base_rate,
                "complexity_factor": 1.5,
                "team_size": 5,
                "timeline_months": 6,
                "estimated_cost": 720000.0,
                "breakdown_details": "Default pricing estimate"
            }