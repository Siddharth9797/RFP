from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum

class RequirementCategory(str, Enum):
    TECHNICAL = "technical"
    FINANCIAL = "financial"
    COMPLIANCE = "compliance"
    OTHER = "other"

class RFPStatus(str, Enum):
    UPLOADED = "uploaded"
    ANALYZING = "analyzing"
    ANALYZED = "analyzed"
    GENERATING_PROPOSAL = "generating_proposal"
    COMPLETED = "completed"
    FAILED = "failed"

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    email: str
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class RFPUpload(BaseModel):
    title: str
    organization: str
    deadline: Optional[str] = None

class RFPMetadata(BaseModel):
    title: str
    organization: str
    deadline: Optional[str]
    scope: Optional[str]

class RequirementItem(BaseModel):
    requirement_text: str
    category: RequirementCategory
    compliance_status: Optional[str] = None

class AnalysisResult(BaseModel):
    metadata: RFPMetadata
    requirements: List[RequirementItem]
    compliance_score: float
    technical_capabilities: List[dict]

class PricingBreakdown(BaseModel):
    base_rate: float
    complexity_factor: float
    team_size: int
    timeline_months: float
    estimated_cost: float
    breakdown_details: str

class ProposalSection(BaseModel):
    executive_summary: str
    technical_section: str
    pricing: str
    compliance_matrix: str
    timeline: str

class RFPResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    organization: str
    deadline: Optional[str]
    status: RFPStatus
    created_at: datetime
    created_by: str

class RFPDetailResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    organization: str
    deadline: Optional[str]
    raw_text: str
    status: RFPStatus
    created_at: datetime
    created_by: str
    analysis_result: Optional[dict] = None

class ProposalResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    rfp_id: str
    executive_summary: str
    technical_section: str
    pricing: str
    compliance_matrix: Optional[str] = None
    timeline: Optional[str] = None
    created_at: datetime