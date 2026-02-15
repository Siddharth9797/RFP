import logging
from typing import Dict
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

logger = logging.getLogger(__name__)

class RFPDiscoveryAgent:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
    
    async def extract_metadata(self, raw_text: str) -> Dict:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"rfp_discovery_{id(self)}",
                system_message="You are an expert at analyzing RFP documents and extracting key metadata. Extract the organization name, deadline, and scope from the provided text. Return ONLY a valid JSON object with keys: title, organization, deadline, scope."
            ).with_model(self.model_provider, self.model_name)
            
            user_message = UserMessage(
                text=f"""Extract metadata from this RFP document:

{raw_text[:3000]}

Return ONLY a JSON object with these fields:
- title: A descriptive title for this RFP
- organization: The organization issuing the RFP
- deadline: The submission deadline (if mentioned)
- scope: A brief summary of the project scope
"""
            )
            
            response = await chat.send_message(user_message)
            
            try:
                metadata = json.loads(response)
            except json.JSONDecodeError:
                response_clean = response.strip()
                if response_clean.startswith('```json'):
                    response_clean = response_clean[7:]
                if response_clean.endswith('```'):
                    response_clean = response_clean[:-3]
                metadata = json.loads(response_clean.strip())
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error in RFPDiscoveryAgent: {str(e)}")
            return {
                "title": "Extracted RFP",
                "organization": "Unknown",
                "deadline": None,
                "scope": "Unable to extract scope automatically"
            }