from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form, BackgroundTasks
from models.schemas import RFPResponse, RFPDetailResponse, RFPStatus
from utils.auth import get_current_user
from utils.file_parser import parse_document
from agents.orchestrator import AgentOrchestrator
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime, timezone
import uuid
import logging
import os
import json
from pathlib import Path

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/rfp", tags=["rfp"])

def get_db():
    from server import db
    return db

async def load_capabilities():
    capabilities_file = Path(__file__).parent.parent / "data" / "seed_capabilities.json"
    with open(capabilities_file, 'r') as f:
        return json.load(f)

@router.post("/upload", response_model=RFPResponse)
async def upload_rfp(
    file: UploadFile = File(...),
    title: str = Form(...),
    organization: str = Form(...),
    deadline: str = Form(None),
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    try:
        file_content = await file.read()
        raw_text = parse_document(file_content, file.filename)
        
        rfp_id = str(uuid.uuid4())
        rfp_doc = {
            "id": rfp_id,
            "title": title,
            "organization": organization,
            "deadline": deadline,
            "raw_text": raw_text,
            "status": RFPStatus.UPLOADED.value,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "created_by": user_id,
            "filename": file.filename
        }
        
        await db.rfps.insert_one(rfp_doc)
        logger.info(f"RFP uploaded: {rfp_id}")
        
        return RFPResponse(
            id=rfp_id,
            title=title,
            organization=organization,
            deadline=deadline,
            status=RFPStatus.UPLOADED,
            created_at=datetime.now(timezone.utc),
            created_by=user_id
        )
    except Exception as e:
        logger.error(f"Error uploading RFP: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to upload RFP: {str(e)}")

@router.get("/list", response_model=list[RFPResponse])
async def list_rfps(
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    rfps = await db.rfps.find({"created_by": user_id}, {"_id": 0, "raw_text": 0}).sort("created_at", -1).to_list(100)
    
    for rfp in rfps:
        if isinstance(rfp.get('created_at'), str):
            rfp['created_at'] = datetime.fromisoformat(rfp['created_at'])
    
    return rfps

@router.get("/{rfp_id}", response_model=RFPDetailResponse)
async def get_rfp(
    rfp_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    rfp = await db.rfps.find_one({"id": rfp_id, "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    if isinstance(rfp.get('created_at'), str):
        rfp['created_at'] = datetime.fromisoformat(rfp['created_at'])
    
    analysis = await db.rfp_analysis.find_one({"rfp_id": rfp_id}, {"_id": 0})
    if analysis:
        rfp['analysis_result'] = analysis
    
    return rfp

async def run_analysis_task(rfp_id: str, raw_text: str, user_id: str, db: AsyncIOMotorDatabase):
    try:
        api_key = os.environ.get('EMERGENT_LLM_KEY')
        orchestrator = AgentOrchestrator(api_key=api_key, model_provider="openai", model_name="gpt-5.2")
        
        capabilities = await load_capabilities()
        
        analysis_result = await orchestrator.analyze_rfp(raw_text, capabilities)
        
        analysis_doc = {
            "rfp_id": rfp_id,
            "metadata": analysis_result['metadata'],
            "requirements": analysis_result['requirements'],
            "compliance_score": analysis_result['compliance_score'],
            "technical_capabilities": analysis_result['technical_capabilities'],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.rfp_analysis.insert_one(analysis_doc)
        
        for req in analysis_result['requirements']:
            req_doc = {
                "id": str(uuid.uuid4()),
                "rfp_id": rfp_id,
                "requirement_text": req['requirement_text'],
                "category": req['category'],
                "compliance_status": "pending",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await db.requirements.insert_one(req_doc)
        
        await db.rfps.update_one(
            {"id": rfp_id},
            {"$set": {"status": RFPStatus.ANALYZED.value}}
        )
        
        logger.info(f"Analysis completed for RFP: {rfp_id}")
    except Exception as e:
        logger.error(f"Error analyzing RFP {rfp_id}: {str(e)}")
        await db.rfps.update_one(
            {"id": rfp_id},
            {"$set": {"status": RFPStatus.FAILED.value}}
        )

@router.post("/{rfp_id}/analyze")
async def analyze_rfp(
    rfp_id: str,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    rfp = await db.rfps.find_one({"id": rfp_id, "created_by": user_id}, {"_id": 0})
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    await db.rfps.update_one(
        {"id": rfp_id},
        {"$set": {"status": RFPStatus.ANALYZING.value}}
    )
    
    background_tasks.add_task(run_analysis_task, rfp_id, rfp['raw_text'], user_id, db)
    
    return {"message": "Analysis started", "rfp_id": rfp_id, "status": RFPStatus.ANALYZING.value}