import logging
from typing import Dict
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class ProposalGenerationAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
    
    async def generate_proposal(self, rfp_data: Dict, analysis_result: Dict, pricing: Dict) -> Dict:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"proposal_gen_{id(self)}",
                system_message="You are an expert proposal writer. Create professional, compelling RFP responses with executive summaries, technical approaches, and clear deliverables."
            ).with_model(self.model_provider, self.model_name)
            
            context = f"""RFP Title: {rfp_data.get('title', 'Unknown')}
Organization: {rfp_data.get('organization', 'Unknown')}
Deadline: {rfp_data.get('deadline', 'Not specified')}

Compliance Score: {analysis_result.get('compliance_score', 0)}%
Estimated Cost: ${pricing.get('estimated_cost', 0):,.2f}
Team Size: {pricing.get('team_size', 0)} people
Timeline: {pricing.get('timeline_months', 0)} months

Requirements Summary:
"""
            
            requirements = analysis_result.get('requirements', [])
            for req in requirements[:10]:
                context += f"- {req.get('requirement_text', '')}\n"
            
            user_message = UserMessage(
                text=f"""{context}

Generate a comprehensive proposal with these sections:
1. Executive Summary (2-3 paragraphs)
2. Technical Approach (detailed methodology)
3. Pricing Details (breakdown and justification)
4. Compliance Matrix (how we meet requirements)
5. Project Timeline (phases and milestones)

Return ONLY a JSON object:
{{
  "executive_summary": "...",
  "technical_section": "...",
  "pricing": "...",
  "compliance_matrix": "...",
  "timeline": "..."
}}
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                proposal = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                proposal = json.loads(response_clean.strip())
            
            return proposal
            
        except Exception as e:
            logger.error(f"Error in ProposalGenerationAgent: {str(e)}")
            return {
                "executive_summary": "We are pleased to submit our proposal for this project.",
                "technical_section": "Our technical approach leverages industry best practices.",
                "pricing": f"Total estimated cost: ${pricing.get('estimated_cost', 0):,.2f}",
                "compliance_matrix": "We meet all specified requirements.",
                "timeline": f"Project duration: {pricing.get('timeline_months', 6)} months"
            }