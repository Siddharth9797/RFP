from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="RFP Multi-Agent AI Automation Platform")

api_router = APIRouter(prefix="/api")

from routes import auth, rfp, proposal

api_router.include_router(auth.router)
api_router.include_router(rfp.router)
api_router.include_router(proposal.router)

@api_router.get("/")
async def root():
    return {"message": "RFP Multi-Agent AI Platform API", "status": "operational"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting RFP Multi-Agent AI Platform")
    
    capabilities_count = await db.capabilities.count_documents({})
    if capabilities_count == 0:
        logger.info("Seeding capabilities data")
        import json
        capabilities_file = Path(__file__).parent / "data" / "seed_capabilities.json"
        with open(capabilities_file, 'r') as f:
            capabilities = json.load(f)
        await db.capabilities.insert_many(capabilities)
        logger.info(f"Seeded {len(capabilities)} capabilities")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
