from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="AI-generated response")
    sources: List[str] = Field(default=[], description="Source documents used for context")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "Based on the uploaded documents, the main topic discussed is...",
                "sources": ["document1.pdf - page 1", "document2.pdf - page 3"],
                "timestamp": "2024-01-01T12:00:00"
            }
        }

class UploadResponse(BaseModel):
    """Response model for file upload endpoint"""
    message: str = Field(..., description="Upload status message")
    filename: str = Field(..., description="Uploaded filename")
    chunks_created: int = Field(..., description="Number of chunks created from the document")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    timestamp: datetime = Field(default_factory=datetime.now, description="Upload timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "File uploaded and processed successfully",
                "filename": "document.pdf",
                "chunks_created": 15,
                "file_size": 1024000,
                "timestamp": "2024-01-01T12:00:00"
            }
        }

class VisionResponse(BaseModel):
    """Response model for vision endpoint"""
    response: str = Field(..., description="AI analysis of the image")
    filename: str = Field(..., description="Analyzed image filename")
    prompt: str = Field(..., description="User's prompt for the image")
    confidence: Optional[float] = Field(None, description="AI confidence score")
    timestamp: datetime = Field(default_factory=datetime.now, description="Analysis timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "The image shows a beautiful sunset over mountains...",
                "filename": "sunset.jpg",
                "prompt": "Describe what you see in this image",
                "confidence": 0.95,
                "timestamp": "2024-01-01T12:00:00"
            }
        }

class ErrorResponse(BaseModel):
    """Response model for error cases"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")

class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str = Field(..., description="Service status")
    message: str = Field(..., description="Status message")
    timestamp: datetime = Field(default_factory=datetime.now, description="Check timestamp")
    services: Optional[Dict[str, str]] = Field(None, description="Individual service statuses")

class DocumentChunk(BaseModel):
    """Model for document chunks"""
    content: str = Field(..., description="Chunk content")
    source: str = Field(..., description="Source document")
    page: Optional[int] = Field(None, description="Source page number")
    chunk_id: str = Field(..., description="Unique chunk identifier")
    similarity_score: Optional[float] = Field(None, description="Similarity score when retrieved")
