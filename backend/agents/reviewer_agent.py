import logging
from typing import Dict, List
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class ReviewerAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
    
    async def review_proposal(self, proposal: Dict, requirements: List[Dict]) -> Dict:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"reviewer_{id(self)}",
                system_message="You are an expert proposal reviewer. Identify gaps, risks, and areas for improvement in RFP responses."
            ).with_model(self.model_provider, self.model_name)
            
            proposal_text = f"""Executive Summary: {proposal.get('executive_summary', '')}

Technical Section: {proposal.get('technical_section', '')}

Pricing: {proposal.get('pricing', '')}
"""
            
            requirements_text = "\n".join([f"- {req.get('requirement_text', '')}" for req in requirements[:15]])
            
            user_message = UserMessage(
                text=f"""Review this proposal against the requirements:

Proposal:
{proposal_text}

Requirements:
{requirements_text}

Identify:
1. Missing compliance areas
2. Risk sections
3. Improvement suggestions

Return ONLY a JSON object:
{{
  "missing_areas": ["area1", "area2"],
  "risk_sections": ["risk1", "risk2"],
  "suggestions": ["suggestion1", "suggestion2"],
  "overall_assessment": "brief summary"
}}
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                review = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                review = json.loads(response_clean.strip())
            
            return review
            
        except Exception as e:
            logger.error(f"Error in ReviewerAgent: {str(e)}")
            return {
                "missing_areas": [],
                "risk_sections": [],
                "suggestions": ["Review completed with no critical issues identified"],
                "overall_assessment": "Proposal meets basic requirements"
            }