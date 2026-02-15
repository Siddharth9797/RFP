import logging
from typing import List, Dict
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class RequirementAnalysisAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
    
    async def extract_requirements(self, raw_text: str) -> List[Dict]:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"requirement_analysis_{id(self)}",
                system_message="You are an expert at analyzing RFP documents and extracting structured requirements. Categorize each requirement as technical, financial, or compliance."
            ).with_model(self.model_provider, self.model_name)
            
            user_message = UserMessage(
                text=f"""Analyze this RFP and extract all requirements. Categorize each as 'technical', 'financial', or 'compliance'.

{raw_text[:4000]}

Return ONLY a JSON array of objects with this structure:
[
  {{
    "requirement_text": "the requirement",
    "category": "technical/financial/compliance"
  }}
]
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                requirements = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                requirements = json.loads(response_clean.strip())
            
            return requirements if isinstance(requirements, list) else []
            
        except Exception as e:
            logger.error(f"Error in RequirementAnalysisAgent: {str(e)}")
            return [
                {
                    "requirement_text": "Failed to extract requirements automatically",
                    "category": "other"
                }
            ]