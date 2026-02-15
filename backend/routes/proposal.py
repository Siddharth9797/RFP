from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import Response
from models.schemas import ProposalResponse
from utils.auth import get_current_user
from utils.pdf_generator import generate_proposal_pdf
from agents.orchestrator import AgentOrchestrator
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime, timezone
import uuid
import logging
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/proposal", tags=["proposal"])

def get_db():
    from server import db
    return db

async def generate_proposal_task(rfp_id: str, user_id: str, db: AsyncIOMotorDatabase):
    try:
        api_key = os.environ.get('EMERGENT_LLM_KEY')
        orchestrator = AgentOrchestrator(api_key=api_key, model_provider="openai", model_name="gpt-5.2")
        
        rfp = await db.rfps.find_one({"id": rfp_id}, {"_id": 0})
        analysis = await db.rfp_analysis.find_one({"rfp_id": rfp_id}, {"_id": 0})
        
        if not analysis:
            raise ValueError("RFP must be analyzed before generating proposal")
        
        proposal_data = await orchestrator.generate_proposal(rfp, analysis)
        
        proposal_id = str(uuid.uuid4())
        proposal_doc = {
            "id": proposal_id,
            "rfp_id": rfp_id,
            "executive_summary": proposal_data.get('executive_summary', ''),
            "technical_section": proposal_data.get('technical_section', ''),
            "pricing": proposal_data.get('pricing', ''),
            "compliance_matrix": proposal_data.get('compliance_matrix', ''),
            "timeline": proposal_data.get('timeline', ''),
            "review": proposal_data.get('review', {}),
            "pricing_details": proposal_data.get('pricing_details', {}),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "created_by": user_id
        }
        
        await db.proposals.insert_one(proposal_doc)
        
        await db.rfps.update_one(
            {"id": rfp_id},
            {"$set": {"status": "completed"}}
        )
        
        logger.info(f"Proposal generated: {proposal_id} for RFP: {rfp_id}")
    except Exception as e:
        logger.error(f"Error generating proposal for RFP {rfp_id}: {str(e)}")
        await db.rfps.update_one(
            {"id": rfp_id},
            {"$set": {"status": "failed"}}
        )

@router.post("/generate/{rfp_id}")
async def generate_proposal(
    rfp_id: str,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    rfp = await db.rfps.find_one({"id": rfp_id, "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    if rfp.get('status') != 'analyzed':
        raise HTTPException(status_code=400, detail="RFP must be analyzed before generating proposal")
    
    await db.rfps.update_one(
        {"id": rfp_id},
        {"$set": {"status": "generating_proposal"}}
    )
    
    background_tasks.add_task(generate_proposal_task, rfp_id, user_id, db)
    
    return {"message": "Proposal generation started", "rfp_id": rfp_id}

@router.get("/rfp/{rfp_id}", response_model=list[ProposalResponse])
async def get_proposals_for_rfp(
    rfp_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    rfp = await db.rfps.find_one({"id": rfp_id, "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    proposals = await db.proposals.find(
        {"rfp_id": rfp_id},
        {"_id": 0, "review": 0, "pricing_details": 0}
    ).to_list(100)
    
    for proposal in proposals:
        if isinstance(proposal.get('created_at'), str):
            proposal['created_at'] = datetime.fromisoformat(proposal['created_at'])
    
    return proposals

@router.get("/{proposal_id}", response_model=ProposalResponse)
async def get_proposal(
    proposal_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    proposal = await db.proposals.find_one({"id": proposal_id}, {"_id": 0})
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    
    rfp = await db.rfps.find_one({"id": proposal['rfp_id'], "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="Access denied")
    
    if isinstance(proposal.get('created_at'), str):
        proposal['created_at'] = datetime.fromisoformat(proposal['created_at'])
    
    return proposal

@router.get("/{proposal_id}/download")
async def download_proposal(
    proposal_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    proposal = await db.proposals.find_one({"id": proposal_id}, {"_id": 0})
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    
    rfp = await db.rfps.find_one({"id": proposal['rfp_id'], "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="Access denied")
    
    proposal_data = {
        "rfp_title": rfp.get('title', 'Untitled RFP'),
        "executive_summary": proposal.get('executive_summary', ''),
        "technical_section": proposal.get('technical_section', ''),
        "pricing": proposal.get('pricing', ''),
        "compliance_matrix": proposal.get('compliance_matrix', ''),
        "timeline": proposal.get('timeline', '')
    }
    
    pdf_bytes = generate_proposal_pdf(proposal_data)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=proposal_{proposal_id}.pdf"
        }
    )