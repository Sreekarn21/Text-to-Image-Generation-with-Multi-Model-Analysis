"""Main FastAPI application."""
import logging
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import torch

from config import settings
from src.models import StableDiffusionGenerator, CLIPAnalyzer, SAM2Segmenter
from src.api import (
    GenerateRequest,
    AnalyzeRequest,
    SegmentRequest,
    ProbeRequest,
    GenerateResponse,
    AnalyzeResponse,
    CLIPAnalysisResponse,
    SegmentationResponse,
    ErrorResponse,
    generate_request_id,
    image_to_base64,
    base64_to_image,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global model instances
models = {
    "generator": None,
    "analyzer": None,
    "segmenter": None,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models on startup and clean up on shutdown."""
    logger.info("Starting up - Loading models...")
    
    try:
        # Check device availability
        if settings.device == "cuda" and not torch.cuda.is_available():
            logger.warning("CUDA requested but not available. Falling back to CPU.")
            settings.device = "cpu"
        
        logger.info(f"Using device: {settings.device}")
        
        # Load models
        logger.info("Loading Stable Diffusion...")
        models["generator"] = StableDiffusionGenerator()
        
        logger.info("Loading CLIP...")
        models["analyzer"] = CLIPAnalyzer()
        
        logger.info("Loading SAM2...")
        models["segmenter"] = SAM2Segmenter()
        
        logger.info("All models loaded successfully!")
        
    except Exception as e:
        logger.error(f"Failed to load models: {str(e)}")
        raise
    
    yield
    
    # Clean up
    logger.info("Shutting down - Cleaning up models...")
    for model_name, model in models.items():
        if model is not None:
            try:
                if hasattr(model, 'clear_memory'):
                    model.clear_memory()
                logger.info(f"{model_name} cleaned up")
            except Exception as e:
                logger.warning(f"Error cleaning up {model_name}: {str(e)}")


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
        "device": settings.device,
        "models_loaded": all(v is not None for v in models.values()),
    }


@app.post(
    "/generate",
    response_model=GenerateResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["Generation"],
    summary="Generate image from text prompt",
)
async def generate(request: GenerateRequest) -> GenerateResponse:
    """Generate image from text prompt using Stable Diffusion.
    
    This endpoint:
    1. Generates an image from the provided text prompt
    2. Analyzes it using CLIP to identify concepts
    3. Segments it using SAM2
    
    Args:
        request: GenerateRequest with prompt and generation parameters
        
    Returns:
        GenerateResponse with generated image, CLIP analysis, and segmentation
        
    Raises:
        HTTPException: If generation fails
    """
    request_id = generate_request_id()
    
    try:
        logger.info(f"[{request_id}] Generating image for prompt: {request.prompt}")
        
        if models["generator"] is None:
            raise RuntimeError("Generator model not loaded")
        
        # Generate image
        start_time = time.time()
        image = models["generator"].generate(
            prompt=request.prompt,
            num_inference_steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            height=request.height,
            width=request.width,
            seed=request.seed,
        )
        gen_time = time.time() - start_time
        logger.info(f"[{request_id}] Image generated in {gen_time:.2f}s")
        
        # Convert to base64
        image_base64 = image_to_base64(image)
        
        # CLIP analysis
        logger.info(f"[{request_id}] Running CLIP analysis...")
        clip_results = models["analyzer"].analyze_image(image)
        clip_analysis = CLIPAnalysisResponse(
            concepts=clip_results["concepts"],
            confidence_scores=clip_results["confidence_scores"],
        )
        
        # Segmentation
        logger.info(f"[{request_id}] Running SAM2 segmentation...")
        seg_results = models["segmenter"].segment(image)
        segmentation = SegmentationResponse(
            num_regions=seg_results.get("num_regions", 0),
            polygons=seg_results.get("polygons", []),
        )
        
        logger.info(f"[{request_id}] Request completed successfully")
        
        return GenerateResponse(
            request_id=request_id,
            generated_image=image_base64,
            clip_analysis=clip_analysis,
            basic_segmentation=segmentation,
        )
        
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[{request_id}] Generation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}",
        )


@app.post(
    "/analyze",
    response_model=AnalyzeResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["Analysis"],
    summary="Analyze existing image",
)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze an existing image using CLIP and SAM2.
    
    This endpoint:
    1. Analyzes image concepts using CLIP
    2. Segments image using SAM2
    
    Args:
        request: AnalyzeRequest with base64 encoded image
        
    Returns:
        AnalyzeResponse with CLIP analysis and segmentation
        
    Raises:
        HTTPException: If analysis fails
    """
    request_id = generate_request_id()
    
    try:
        logger.info(f"[{request_id}] Analyzing image...")
        
        # Decode image
        image = base64_to_image(request.image_base64)
        
        # CLIP analysis
        logger.info(f"[{request_id}] Running CLIP analysis...")
        clip_results = models["analyzer"].analyze_image(image)
        clip_analysis = CLIPAnalysisResponse(
            concepts=clip_results["concepts"],
            confidence_scores=clip_results["confidence_scores"],
        )
        
        # Segmentation
        logger.info(f"[{request_id}] Running SAM2 segmentation...")
        seg_results = models["segmenter"].segment(image)
        segmentation = SegmentationResponse(
            num_regions=seg_results.get("num_regions", 0),
            polygons=seg_results.get("polygons", []),
        )
        
        logger.info(f"[{request_id}] Analysis completed successfully")
        
        return AnalyzeResponse(
            request_id=request_id,
            clip_analysis=clip_analysis,
            segmentation=segmentation,
        )
        
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[{request_id}] Analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}",
        )


@app.post(
    "/segment",
    tags=["Segmentation"],
    summary="Detailed segmentation with optional prompts",
)
async def segment(request: SegmentRequest) -> dict:
    """Perform detailed segmentation with optional point or box prompts.
    
    This endpoint provides advanced segmentation capabilities with
    prompt-based region selection.
    
    Args:
        request: SegmentRequest with image and optional prompts
        
    Returns:
        Dictionary with segmentation results
        
    Raises:
        HTTPException: If segmentation fails
    """
    request_id = generate_request_id()
    
    try:
        logger.info(f"[{request_id}] Segmenting image...")
        
        # Decode image
        image = base64_to_image(request.image_base64)
        
        # Perform segmentation
        if request.points or request.boxes:
            seg_results = models["segmenter"].segment_with_prompts(
                image=image,
                points=request.points,
                boxes=request.boxes,
            )
        else:
            seg_results = models["segmenter"].segment(image)
        
        logger.info(f"[{request_id}] Segmentation completed")
        
        return {
            "request_id": request_id,
            "segmentation": {
                "num_regions": seg_results.get("num_regions", 0),
                "polygons": seg_results.get("polygons", []),
            }
        }
        
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[{request_id}] Segmentation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Segmentation failed: {str(e)}",
        )


@app.post(
    "/probe",
    tags=["Analysis"],
    summary="Probe image for specific concepts",
)
async def probe(request: ProbeRequest) -> dict:
    """Check for specific concepts in image.
    
    This endpoint allows you to input specific concepts and check
    their presence in both the full image and segmented regions.
    
    Args:
        request: ProbeRequest with image and concepts to check
        
    Returns:
        Dictionary with probe results for each concept
        
    Raises:
        HTTPException: If probing fails
    """
    request_id = generate_request_id()
    
    try:
        logger.info(f"[{request_id}] Probing for concepts: {request.concepts}")
        
        # Decode image
        image = base64_to_image(request.image_base64)
        
        # Probe concepts
        probe_results = models["analyzer"].probe_concepts(image, request.concepts)
        
        logger.info(f"[{request_id}] Probing completed")
        
        return {
            "request_id": request_id,
            "concepts": request.concepts,
            "global_analysis": probe_results,
        }
        
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[{request_id}] Probing failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Probing failed: {str(e)}",
        )


@app.post(
    "/visualize",
    tags=["Visualization"],
    summary="Generate segmentation visualization",
)
async def visualize(request: AnalyzeRequest) -> dict:
    """Generate visualization of segmentation results.
    
    Creates overlay images showing segmentation boundaries and
    optionally extracts individual segmented regions.
    
    Args:
        request: AnalyzeRequest with image to visualize
        
    Returns:
        Dictionary with visualization results
        
    Raises:
        HTTPException: If visualization fails
    """
    request_id = generate_request_id()
    
    try:
        logger.info(f"[{request_id}] Generating visualization...")
        
        # Decode image
        image = base64_to_image(request.image_base64)
        
        # Get segmentation
        seg_results = models["segmenter"].segment(image)
        
        logger.info(f"[{request_id}] Visualization completed")
        
        return {
            "request_id": request_id,
            "original_image": request.image_base64,
            "segmentation": {
                "num_regions": seg_results.get("num_regions", 0),
                "polygons": seg_results.get("polygons", []),
            }
        }
        
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[{request_id}] Visualization failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Visualization failed: {str(e)}",
        )


@app.get("/", tags=["Root"])
async def root() -> dict:
    """API root endpoint with documentation links."""
    return {
        "name": "Text-to-Image Generation Pipeline",
        "version": "1.0.0",
        "description": "REST API for generating and analyzing images with multi-model integration",
        "docs": "/docs",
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
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )
