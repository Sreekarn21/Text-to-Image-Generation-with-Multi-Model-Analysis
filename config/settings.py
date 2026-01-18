"""Configuration settings for the image generation pipeline."""
import os
from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    api_reload: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    
    # Device Configuration
    device: Literal["cuda", "cpu"] = os.getenv("DEVICE", "cuda")
    compute_type: Literal["float32", "float16"] = os.getenv("COMPUTE_TYPE", "float32")
    
    # Model Configuration
    stable_diffusion_model: str = os.getenv(
        "STABLE_DIFFUSION_MODEL", 
        "runwayml/stable-diffusion-v1-5"
    )
    clip_model: str = os.getenv("CLIP_MODEL", "openai/clip-vit-base-patch32")
    sam2_model: str = os.getenv("SAM2_MODEL", "facebook/sam2-hiera-large")
    
    # Request Configuration
    max_queue_size: int = int(os.getenv("MAX_QUEUE_SIZE", "10"))
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "300"))
    max_prompt_length: int = int(os.getenv("MAX_PROMPT_LENGTH", "512"))
    
    # Output Configuration
    output_dir: str = os.getenv("OUTPUT_DIR", "./outputs")
    save_images: bool = os.getenv("SAVE_IMAGES", "true").lower() == "true"
    
    # Default generation parameters
    default_num_inference_steps: int = 50
    default_guidance_scale: float = 7.5
    default_image_height: int = 512
    default_image_width: int = 512
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
