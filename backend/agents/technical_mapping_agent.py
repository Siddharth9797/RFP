import logging
from typing import List, Dict, Tuple
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class TechnicalMappingAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
    
    async def map_capabilities(self, requirements: List[Dict], capabilities: List[Dict]) -> Tuple[float, List[Dict]]:
        try:
            capabilities_text = "\n".join([f"- {cap['capability_name']}: {cap['description']} ({cap['experience_years']} years)" for cap in capabilities])
            requirements_text = "\n".join([f"- {req['requirement_text']}" for req in requirements if req.get('category') == 'technical'])
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"technical_mapping_{id(self)}",
                system_message="You are an expert at mapping technical requirements to organizational capabilities and calculating compliance scores."
            ).with_model(self.model_provider, self.model_name)
            
            user_message = UserMessage(
                text=f"""Given these technical requirements:
{requirements_text}

And these organizational capabilities:
{capabilities_text}

Calculate a compliance score (0-100) and identify which capabilities match which requirements.

Return ONLY a JSON object with this structure:
{{
  "compliance_score": 85.5,
  "matched_capabilities": [
    {{
      "requirement": "requirement text",
      "capability": "capability name",
      "match_confidence": "high/medium/low"
    }}
  ]
}}
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                result = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                result = json.loads(response_clean.strip())
            
            compliance_score = result.get('compliance_score', 70.0)
            matched_capabilities = result.get('matched_capabilities', [])
            
            return compliance_score, matched_capabilities
            
        except Exception as e:
            logger.error(f"Error in TechnicalMappingAgent: {str(e)}")
            return 70.0, []