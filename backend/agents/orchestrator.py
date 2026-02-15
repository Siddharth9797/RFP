import logging
from typing import Dict, List
from .rfp_discovery_agent import RFPDiscoveryAgent
from .requirement_analysis_agent import RequirementAnalysisAgent
from .technical_mapping_agent import TechnicalMappingAgent
from .pricing_agent import PricingAgent
from .proposal_generation_agent import ProposalGenerationAgent
from .reviewer_agent import ReviewerAgent

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    def __init__(self, api_key: str, model_provider: str = "openai", model_name: str = "gpt-5.2"):
        self.api_key = api_key
        self.model_provider = model_provider
        self.model_name = model_name
        
        self.discovery_agent = RFPDiscoveryAgent(api_key, model_provider, model_name)
        self.requirement_agent = RequirementAnalysisAgent(api_key, model_provider, model_name)
        self.mapping_agent = TechnicalMappingAgent(api_key, model_provider, model_name)
        self.pricing_agent = PricingAgent(api_key, model_provider, model_name)
        self.proposal_agent = ProposalGenerationAgent(api_key, model_provider, model_name)
        self.reviewer_agent = ReviewerAgent(api_key, model_provider, model_name)
    
    async def analyze_rfp(self, raw_text: str, capabilities: List[Dict]) -> Dict:
        logger.info("Starting RFP analysis orchestration")
        
        metadata = await self.discovery_agent.extract_metadata(raw_text)
        logger.info(f"Extracted metadata: {metadata.get('title')}")
        
        requirements = await self.requirement_agent.extract_requirements(raw_text)
        logger.info(f"Extracted {len(requirements)} requirements")
        
        compliance_score, matched_capabilities = await self.mapping_agent.map_capabilities(
            requirements, capabilities
        )
        logger.info(f"Compliance score: {compliance_score}%")
        
        return {
            "metadata": metadata,
            "requirements": requirements,
            "compliance_score": compliance_score,
            "technical_capabilities": matched_capabilities
        }
    
    async def generate_proposal(self, rfp_data: Dict, analysis_result: Dict) -> Dict:
        logger.info("Starting proposal generation orchestration")
        
        pricing = await self.pricing_agent.estimate_pricing(
            analysis_result['requirements'],
            analysis_result['metadata'].get('scope', '')
        )
        logger.info(f"Estimated cost: ${pricing['estimated_cost']:,.2f}")
        
        proposal = await self.proposal_agent.generate_proposal(
            rfp_data, analysis_result, pricing
        )
        logger.info("Generated proposal sections")
        
        review = await self.reviewer_agent.review_proposal(
            proposal, analysis_result['requirements']
        )
        logger.info("Completed proposal review")
        
        proposal['review'] = review
        proposal['pricing_details'] = pricing
        
        return proposal