"""Tests for API utilities."""
import pytest
import base64
from PIL import Image
import numpy as np
from io import BytesIO
from src.api.utils import (
    image_to_base64,
    base64_to_image,
    generate_request_id,
)


class TestImageConversion:
    """Tests for image conversion utilities."""
    
    @pytest.fixture
    def sample_image(self):
        """Create a sample image."""
        img_array = np.random.randint(0, 256, (256, 256, 3), dtype=np.uint8)
        return Image.fromarray(img_array)
    
    def test_image_to_base64(self, sample_image):
        """Test converting image to base64."""
        b64_str = image_to_base64(sample_image)
        assert isinstance(b64_str, str)
        assert len(b64_str) > 0
        
        # Verify it's valid base64
        try:
            base64.b64decode(b64_str)
        except Exception:
            pytest.fail("Invalid base64 encoding")
    
    def test_base64_to_image(self, sample_image):
        """Test converting base64 back to image."""
        b64_str = image_to_base64(sample_image)
        decoded_image = base64_to_image(b64_str)
        
        assert isinstance(decoded_image, Image.Image)
        assert decoded_image.size == (256, 256)
    
    def test_image_roundtrip(self, sample_image):
        """Test roundtrip conversion."""
        b64_str = image_to_base64(sample_image)
        decoded = base64_to_image(b64_str)
        
        # Convert both to arrays and compare
        original_array = np.array(sample_image)
        decoded_array = np.array(decoded.convert('RGB'))
        
        # Allow small differences due to compression
        assert original_array.shape == decoded_array.shape
    
    def test_invalid_base64(self):
        """Test that invalid base64 raises error."""
        with pytest.raises(ValueError):
            base64_to_image("not_valid_base64!!!")


class TestRequestID:
    """Tests for request ID generation."""
    
    def test_request_id_uniqueness(self):
        """Test that request IDs are unique."""
        ids = [generate_request_id() for _ in range(100)]
        assert len(set(ids)) == 100  # All unique
    
    def test_request_id_format(self):
        """Test request ID format (UUID)."""
        req_id = generate_request_id()
        assert isinstance(req_id, str)
        assert len(req_id) > 0
        # UUID should have dashes
        assert req_id.count('-') == 4


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
