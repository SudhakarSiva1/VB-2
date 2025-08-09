from pydantic import BaseModel, Field
from typing import Optional, List

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    query: str = Field(..., min_length=1, max_length=1000, description="User's question or message")
    max_tokens: Optional[int] = Field(None, ge=1, le=4000, description="Maximum tokens for response")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Response creativity level")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the main topic discussed in the uploaded documents?",
                "max_tokens": 2048,
                "temperature": 0.7
            }
        }

class VisionRequest(BaseModel):
    """Request model for vision endpoint (used for form data validation)"""
    prompt: str = Field(..., min_length=1, max_length=500, description="Question about the image")
    max_tokens: Optional[int] = Field(None, ge=1, le=4000, description="Maximum tokens for response")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "What objects do you see in this image?",
                "max_tokens": 1000
            }
        }

class EmbeddingRequest(BaseModel):
    """Request model for embedding operations"""
    texts: List[str] = Field(..., description="List of texts to embed")
    
class SearchRequest(BaseModel):
    """Request model for similarity search"""
    query: str = Field(..., min_length=1, description="Search query")
    k: Optional[int] = Field(5, ge=1, le=20, description="Number of results to return")
    threshold: Optional[float] = Field(0.0, ge=0.0, le=1.0, description="Similarity threshold")
