"""Utility functions for the API."""
import base64
import uuid
import logging
from PIL import Image
from io import BytesIO
from typing import Tuple
import os

logger = logging.getLogger(__name__)


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return str(uuid.uuid4())


def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
    """Convert PIL Image to base64 string.
    
    Args:
        image: PIL Image object
        format: Image format (default: PNG)
        
    Returns:
        Base64 encoded image string
    """
    try:
        buffered = BytesIO()
        image.save(buffered, format=format)
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str
    except Exception as e:
        logger.error(f"Failed to convert image to base64: {str(e)}")
        raise


def base64_to_image(image_base64: str) -> Image.Image:
    """Convert base64 string to PIL Image.
    
    Args:
        image_base64: Base64 encoded image string
        
    Returns:
        PIL Image object
        
    Raises:
        ValueError: If image_base64 is invalid
    """
    try:
        image_data = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_data))
        return image
    except Exception as e:
        logger.error(f"Failed to convert base64 to image: {str(e)}")
        raise ValueError(f"Invalid base64 image: {str(e)}")


def save_image(image: Image.Image, output_dir: str, filename: str) -> str:
    """Save image to disk.
    
    Args:
        image: PIL Image to save
        output_dir: Output directory
        filename: Filename (without extension)
        
    Returns:
        Path to saved image
    """
    try:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, f"{filename}.png")
        image.save(filepath)
        logger.info(f"Image saved to {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Failed to save image: {str(e)}")
        raise


def numpy_mask_to_base64(mask) -> str:
    """Convert numpy mask to base64 encoded image.
    
    Args:
        mask: Numpy array (binary or uint8)
        
    Returns:
        Base64 encoded image
    """
    try:
        import numpy as np
        
        # Convert to uint8 if needed
        if mask.dtype != np.uint8:
            mask = (mask * 255).astype(np.uint8)
        
        mask_image = Image.fromarray(mask)
        return image_to_base64(mask_image)
    except Exception as e:
        logger.error(f"Failed to convert mask to base64: {str(e)}")
        raise


def create_segmentation_overlay(
    image: Image.Image,
    polygons: list,
    colors: list = None,
) -> Image.Image:
    """Create overlay image with segmentation polygons.
    
    Args:
        image: Original PIL Image
        polygons: List of polygon coordinates
        colors: List of RGB colors (optional)
        
    Returns:
        Overlay PIL Image
    """
    try:
        from PIL import ImageDraw
        import colorsys
        import random
        
        overlay = image.copy()
        draw = ImageDraw.Draw(overlay, 'RGBA')
        
        if colors is None:
            # Generate random colors
            colors = []
            for i in range(len(polygons)):
                hue = i / max(len(polygons), 1)
                rgb = tuple(int(x * 255) for x in colorsys.hsv_to_rgb(hue, 0.7, 0.9))
                colors.append(rgb + (128,))  # Add alpha
        
        for polygon, color in zip(polygons, colors):
            if polygon and len(polygon) > 2:
                # Convert to tuple format for PIL
                poly_tuple = [tuple(pt) for pt in polygon]
                draw.polygon(poly_tuple, fill=color, outline=color[:3] + (255,))
        
        return overlay
    except Exception as e:
        logger.error(f"Failed to create segmentation overlay: {str(e)}")
        return image
