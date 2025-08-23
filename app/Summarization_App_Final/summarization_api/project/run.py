import sys
import os
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from typing import Optional
import uvicorn
import json
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import local modules
try:
    from summarizer import SummarizationModel, direct_summarize
    from schemas import SummarizationRequest, SummarizationResponse, HealthResponse
except ImportError:
    # Fallback for direct execution
    logger.warning("Could not import local modules, using fallback implementation")
    
    # Simple fallback implementations
    from pydantic import BaseModel
    from typing import Optional
    
    class SummarizationRequest(BaseModel):
        text: str
        max_length: int = 150
        min_length: int = 30
    
    class SummarizationResponse(BaseModel):
        summary: str
        original_length: int
        summary_length: int
        processing_time: float
    
    class HealthResponse(BaseModel):
        status: str
        model_loaded: bool = False
    
    def direct_summarize(text, max_length=150, min_length=30):
        """Simple fallback summarization"""
        start_time = time.time()
        # Simple text truncation as fallback
        if len(text) > max_length:
            summary = text[:max_length] + "..."
        else:
            summary = text
        processing_time = time.time() - start_time
        return summary, processing_time

# Global model instance
summarizer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for FastAPI app"""
    global summarizer
    try:
        # Try to load the model if available
        model_path = "trained_models/summarization_model.pkl"
        if os.path.exists(model_path):
            summarizer = SummarizationModel(model_path)
            summarizer.load_model()
            logger.info("✅ Model loaded during startup")
        else:
            logger.warning("❌ Model file not found, using fallback mode")
            summarizer = None
    except Exception as e:
        logger.error(f"❌ Failed to load model: {str(e)}")
        logger.info("🔄 Using fallback summarization mode")
        summarizer = None
    yield

app = FastAPI(
    title="Medical Text Summarization API",
    description="API for medical text summarization using machine learning",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.middleware("http")
async def catch_errors(request: Request, call_next):
    """Middleware to catch errors and return helpful messages"""
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "error": str(e)}
        )

def get_summarizer():
    """Dependency to get the summarizer instance"""
    return summarizer

@app.get("/")
async def root():
    return {"message": "Medical Text Summarization API", "version": "1.0.0"}

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        model_loaded=summarizer is not None and hasattr(summarizer, 'is_loaded') and summarizer.is_loaded
    )

@app.post("/summarize", response_model=SummarizationResponse)
async def summarize_text(request: SummarizationRequest):
    """Summarize input text (proper JSON format)"""
    try:
        start_time = time.time()
        
        if summarizer and hasattr(summarizer, 'summarize'):
            # Use the trained model if available
            summary, processing_time = summarizer.summarize(
                request.text, 
                request.max_length, 
                request.min_length
            )
        else:
            # Use fallback summarization
            summary, processing_time = direct_summarize(
                request.text, 
                request.max_length, 
                request.min_length
            )
        
        return SummarizationResponse(
            summary=summary,
            original_length=len(request.text),
            summary_length=len(summary),
            processing_time=round(processing_time, 4)
        )
        
    except Exception as e:
        logger.error(f"Summarization error: {str(e)}")
        # Fallback to direct summarization on error
        summary, processing_time = direct_summarize(
            request.text, 
            request.max_length or 150, 
            request.min_length or 30
        )
        return SummarizationResponse(
            summary=summary,
            original_length=len(request.text),
            summary_length=len(summary),
            processing_time=round(processing_time, 4)
        )

@app.post("/summarize/raw")
async def summarize_raw_text(request: Request):
    """Accept raw text that might have JSON issues"""
    try:
        # Get raw body
        body_bytes = await request.body()
        body_str = body_bytes.decode('utf-8', errors='ignore').strip()
        
        # Default values
        text = body_str
        max_length = 150
        min_length = 30
        
        # Try to parse as JSON if it looks like JSON
        if body_str.startswith('{') and body_str.endswith('}'):
            try:
                data = json.loads(body_str)
                text = data.get('text', body_str)
                max_length = data.get('max_length', 150)
                min_length = data.get('min_length', 30)
            except json.JSONDecodeError:
                # If JSON parsing fails, use the whole body as text
                pass
        
        # Summarize the text
        summary, processing_time = direct_summarize(text, max_length, min_length)
        
        return {
            "summary": summary,
            "original_length": len(text),
            "summary_length": len(summary),
            "processing_time": round(processing_time, 4),
            "input_type": "raw_text" if text == body_str else "json"
        }
        
    except Exception as e:
        logger.error(f"Raw summarization error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Processing error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)