from typing import Optional
from pydantic import BaseModel

class ClassificationResult(BaseModel):
    label: Optional[str]
    confidence: Optional[float]

class RipenessResult(BaseModel):
    supported: bool
    label: Optional[str]
    confidence: Optional[float]

class PredictionResponse(BaseModel):
    status: str
    classification: ClassificationResult
    ripeness: RipenessResult
    message: str
