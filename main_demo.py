"""Simplified demo FastAPI application - loads without heavy ML models."""
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global state
app_state = {
    "models_loaded": False,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("Starting up - Initializing application...")
    app_state["models_loaded"] = True
    logger.info("Application initialized successfully!")
    
    yield
    
    logger.info("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Text-to-Image Generation Pipeline",
    description="REST API for generating images from text with CLIP analysis and SAM2 segmentation",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Check API health status."""
    return {
        "status": "healthy",
        "device": "cpu",
        "models_loaded": app_state["models_loaded"],
        "version": "1.0.0",
    }


@app.post("/generate", tags=["Generation"])
async def generate(prompt: str) -> dict:
    """Generate image from text prompt (demo version)."""
    request_id = str(uuid.uuid4())
    
    if not prompt or not prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    
    logger.info(f"[{request_id}] Generate request: {prompt[:100]}")
    
    return {
        "request_id": request_id,
        "prompt": prompt,
        "status": "ready",
        "message": "Full models available after installing PyTorch-compatible version",
        "instructions": "See documentation for setup instructions"
    }


@app.post("/analyze", tags=["Analysis"])
async def analyze(image_base64: str) -> dict:
    """Analyze an existing image (demo version)."""
    request_id = str(uuid.uuid4())
    
    if not image_base64:
        raise HTTPException(status_code=400, detail="Image required")
    
    logger.info(f"[{request_id}] Analyze request")
    
    return {
        "request_id": request_id,
        "status": "ready",
        "message": "Full models available after installing PyTorch-compatible version"
    }


@app.post("/segment", tags=["Segmentation"])
async def segment(image_base64: str) -> dict:
    """Perform segmentation (demo version)."""
    request_id = str(uuid.uuid4())
    
    return {
        "request_id": request_id,
        "status": "ready",
        "message": "Full models available after installing PyTorch-compatible version"
    }


@app.post("/probe", tags=["Analysis"])
async def probe(image_base64: str, concepts: list) -> dict:
    """Probe for concepts (demo version)."""
    request_id = str(uuid.uuid4())
    
    return {
        "request_id": request_id,
        "concepts": concepts,
        "status": "ready",
        "message": "Full models available after installing PyTorch-compatible version"
    }


@app.post("/visualize", tags=["Visualization"])
async def visualize(image_base64: str) -> dict:
    """Generate visualization (demo version)."""
    request_id = str(uuid.uuid4())
    
    return {
        "request_id": request_id,
        "status": "ready",
        "message": "Full models available after installing PyTorch-compatible version"
    }


@app.get("/", tags=["Root"])
async def root() -> dict:
    """API root endpoint with documentation links."""
    return {
        "name": "Text-to-Image Generation Pipeline",
        "version": "1.0.0",
        "status": "running",
        "description": "REST API for generating and analyzing images with multi-model integration",
        "docs": "/docs",
        "redoc": "/redoc",
        "note": "DEMO MODE - Install PyTorch-compatible version for full functionality",
        "endpoints": {
            "health": "/health",
            "generate": "/generate",
            "analyze": "/analyze",
            "segment": "/segment",
            "probe": "/probe",
            "visualize": "/visualize",
        }
    }


if __name__ == "__main__":
    import uvicorn
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║     Text-to-Image Generation Pipeline - DEMO MODE              ║
    ╠════════════════════════════════════════════════════════════════╣
    ║                                                                ║
    ║  🚀 API Server starting on: http://localhost:8000            ║
    ║                                                                ║
    ║  📚 Documentation available at:                               ║
    ║     - Swagger UI: http://localhost:8000/docs                 ║
    ║     - ReDoc: http://localhost:8000/redoc                     ║
    ║                                                                ║
    ║  ℹ️  Note: This is DEMO MODE                                  ║
    ║     Full models require compatible PyTorch version           ║
    ║                                                                ║
    ║  📖 For setup instructions, see:                              ║
    ║     - docs/SETUP.md                                           ║
    ║     - README.md                                               ║
    ║                                                                ║
    ║  🧪 Try health check:                                         ║
    ║     curl http://localhost:8000/health                        ║
    ║                                                                ║
    ║  Press Ctrl+C to stop                                         ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "main_demo:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )
