from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class AssessmentCreate(BaseModel):
    target: str = Field(..., min_length=1)
    modules: List[str] = Field(default_factory=list)
    options: Dict[str, Any] = Field(default_factory=dict)


class AssessmentResponse(BaseModel):
    status: str
    assessment_id: Optional[str] = None
    target: str
    modules: List[str]
    message: str


class AssessmentRunResponse(BaseModel):
    status: str
    assessment_id: str
    module: str
    result: Any