from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv
from loguru import logger
import sys

from app.models.requests import ChatRequest, VisionRequest
from app.models.responses import ChatResponse, UploadResponse, VisionResponse
from app.services.ai_service import AIService
from app.services.embeddings_service import EmbeddingsService
from app.services.file_service import FileService
from app.services.vision_service import VisionService

# Load environment variables
load_dotenv("../.env")  # Load from parent directory

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO", format="{time} | {level} | {message}")

app = FastAPI(
    title="AI-Powered RAG Application",
    description="Production-ready AI application with RAG and vision capabilities",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services based on AI provider
ai_provider = os.getenv("AI_PROVIDER", "openai")

if ai_provider == "groq":
    from app.services.groq_service import GroqService, GroqVisionService
    ai_service = GroqService()
    vision_service = GroqVisionService()
    logger.info(f"✅ Using Groq AI provider with model: {os.getenv('GROQ_MODEL', 'llama3-8b-8192')}")
else:
    ai_service = AIService()
    vision_service = VisionService()
    logger.info(f"✅ Using OpenAI provider")

embeddings_service = EmbeddingsService()
file_service = FileService()

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AI-Powered RAG Application...")
    await embeddings_service.initialize()
    logger.info("Services initialized successfully")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "AI-Powered RAG Application is running!", "status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint with RAG capabilities
    Retrieves relevant documents and generates context-aware responses
    """
    try:
        logger.info(f"Received chat request: {request.query[:100]}...")
        
        # Retrieve relevant documents if available
        relevant_docs = await embeddings_service.search_similar(request.query, k=5)
        
        # Generate response with context
        response = await ai_service.generate_response(
            query=request.query,
            context=relevant_docs,
            max_tokens=int(os.getenv("MAX_TOKENS", 2048))
        )
        
        logger.info("Chat response generated successfully")
        return ChatResponse(
            response=response,
            sources=relevant_docs[:3] if relevant_docs else []
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

@app.post("/api/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process documents for RAG
    Supports PDF and text files, chunks them, and stores embeddings
    """
    try:
        logger.info(f"Received file upload: {file.filename}")
        
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.txt', '.docx')):
            raise HTTPException(
                status_code=400, 
                detail="Only PDF, TXT, and DOCX files are supported"
            )
        
        # Process file
        chunks = await file_service.process_file(file)
        logger.info(f"File processed into {len(chunks)} chunks")
        
        # Generate and store embeddings
        await embeddings_service.add_documents(chunks, file.filename)
        
        logger.info(f"File {file.filename} processed successfully")
        return UploadResponse(
            message=f"File {file.filename} uploaded and processed successfully",
            chunks_created=len(chunks),
            filename=file.filename
        )
        
    except Exception as e:
        logger.error(f"Error in upload endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.post("/api/vision", response_model=VisionResponse)
async def vision_analysis(
    file: UploadFile = File(...),
    prompt: str = Form(...)
):
    """
    Vision endpoint for image understanding
    Accepts images and returns AI analysis based on the prompt
    """
    try:
        logger.info(f"Received vision request for image: {file.filename}")
        
        # Validate file type
        if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            raise HTTPException(
                status_code=400,
                detail="Only JPG, JPEG, PNG, and WEBP images are supported"
            )
        
        # Process image
        response = await vision_service.analyze_image(file, prompt)
        
        logger.info("Vision analysis completed successfully")
        return VisionResponse(
            response=response,
            filename=file.filename,
            prompt=prompt
        )
        
    except Exception as e:
        logger.error(f"Error in vision endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Vision analysis failed: {str(e)}")

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
