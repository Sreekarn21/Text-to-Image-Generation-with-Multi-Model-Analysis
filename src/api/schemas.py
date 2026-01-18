"""Request and response models for the API."""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum


class GenerateRequest(BaseModel):
    """Request model for image generation."""
    prompt: str = Field(..., min_length=1, max_length=512, description="Text prompt for image generation")
    num_inference_steps: int = Field(50, ge=1, le=100, description="Number of denoising steps")
    guidance_scale: float = Field(7.5, ge=1.0, le=20.0, description="Guidance scale for classifier-free guidance")
    height: int = Field(512, ge=256, le=1024, description="Image height")
    width: int = Field(512, ge=256, le=1024, description="Image width")
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "A beautiful sunset over mountains",
                "num_inference_steps": 50,
                "guidance_scale": 7.5,
                "height": 512,
                "width": 512,
            }
        }


class AnalyzeRequest(BaseModel):
    """Request model for image analysis."""
    image_base64: str = Field(..., description="Base64 encoded image")
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            }
        }


class SegmentRequest(BaseModel):
    """Request model for segmentation."""
    image_base64: str = Field(..., description="Base64 encoded image")
    points: Optional[List[List[int]]] = Field(None, description="List of [x, y] coordinates for point prompts")
    boxes: Optional[List[List[int]]] = Field(None, description="List of [x1, y1, x2, y2] for box prompts")
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            }
        }


class ProbeRequest(BaseModel):
    """Request model for concept probing."""
    image_base64: str = Field(..., description="Base64 encoded image")
    concepts: List[str] = Field(..., min_items=1, description="List of concepts to probe")
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                "concepts": ["dog", "cat", "person"]
            }
        }


class VisualizeRequest(BaseModel):
    """Request model for visualization."""
    image_base64: str = Field(..., description="Base64 encoded image")
    show_segmentation: bool = Field(True, description="Show segmentation overlays")
    show_regions: bool = Field(True, description="Extract individual regions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                "show_segmentation": True,
                "show_regions": True
            }
        }


class CLIPAnalysisResponse(BaseModel):
    """Response model for CLIP analysis."""
    concepts: List[str] = Field(..., description="Identified concepts")
    confidence_scores: Dict[str, float] = Field(..., description="Confidence scores for each concept")


class SegmentationResponse(BaseModel):
    """Response model for segmentation."""
    num_regions: int = Field(..., description="Number of segmented regions")
    polygons: List[List[List[int]]] = Field(..., description="Polygon coordinates for each region")
    masks: Optional[List[str]] = Field(None, description="Base64 encoded masks")


class RegionalAnalysis(BaseModel):
    """Response model for regional CLIP analysis."""
    region_id: str = Field(..., description="Region identifier")
    concepts: List[str] = Field(..., description="Concepts identified in this region")
    confidence_scores: Dict[str, float] = Field(..., description="Confidence scores")
    polygon: List[List[int]] = Field(..., description="Polygon coordinates")
    image: Optional[str] = Field(None, description="Base64 encoded region image")


class GenerateResponse(BaseModel):
    """Response model for generation endpoint."""
    request_id: str = Field(..., description="Unique request identifier")
    generated_image: str = Field(..., description="Base64 encoded generated image")
    clip_analysis: CLIPAnalysisResponse = Field(..., description="CLIP analysis of generated image")
    basic_segmentation: SegmentationResponse = Field(..., description="Basic segmentation results")


class AnalyzeResponse(BaseModel):
    """Response model for analyze endpoint."""
    request_id: str = Field(..., description="Unique request identifier")
    clip_analysis: CLIPAnalysisResponse = Field(..., description="CLIP analysis results")
    segmentation: SegmentationResponse = Field(..., description="Segmentation results")


class ExtendedGenerateResponse(BaseModel):
    """Extended response model with regional analysis."""
    request_id: str = Field(..., description="Unique request identifier")
    generated_image: str = Field(..., description="Base64 encoded generated image")
    clip_analysis: CLIPAnalysisResponse = Field(..., description="CLIP analysis of full image")
    segmentation: SegmentationResponse = Field(..., description="Detailed segmentation results")
    regional_analysis: Optional[List[RegionalAnalysis]] = Field(None, description="Analysis of each region")


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str = Field(..., description="Error message")
    request_id: Optional[str] = Field(None, description="Request identifier if available")
    details: Optional[str] = Field(None, description="Additional error details")
