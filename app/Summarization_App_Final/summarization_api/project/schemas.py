from pydantic import BaseModel
from typing import Optional

class SummarizationRequest(BaseModel):
    text: str
    max_length: Optional[int] = 150
    min_length: Optional[int] = 30

class SummarizationResponse(BaseModel):
    summary: str
    original_length: int
    summary_length: int
    processing_time: float

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool