from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from datetime import datetime

class JobStatus(BaseModel):
    job_id: str
    status: str  # pending, running, completed, failed, killed
    progress: float = 0.0
    message: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    results: Optional[Dict] = None
    logs: List[str] = Field(default_factory=list)

class ScanRequest(BaseModel):
    project_path: Optional[str] = None  # for local path
    # zip file will be handled via Form in endpoint

class ConversionRequest(BaseModel):
    job_id: str
    project_path: Optional[str] = None
    tolerances: Dict = Field(default_factory=lambda: {"float_tol": 1e-6, "row_tol": 0.0})