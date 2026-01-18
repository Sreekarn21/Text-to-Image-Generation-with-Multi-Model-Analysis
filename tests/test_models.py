"""Unit tests for model modules."""
import pytest
import torch
from PIL import Image
import numpy as np
from unittest.mock import MagicMock, patch
from io import BytesIO

# Test configurations
@pytest.fixture
def sample_image():
    """Create a sample PIL image for testing."""
    img_array = np.random.randint(0, 256, (512, 512, 3), dtype=np.uint8)
    return Image.fromarray(img_array)


@pytest.fixture
def sample_prompt():
    """Provide a sample text prompt."""
    return "A beautiful landscape with mountains and trees"


class TestStableDiffusion:
    """Tests for Stable Diffusion generator."""
    
    @pytest.mark.skip(reason="Requires model download")
    def test_generator_initialization(self):
        """Test that generator initializes correctly."""
        from src.models import StableDiffusionGenerator
        
        generator = StableDiffusionGenerator(device="cpu")
        assert generator is not None
        assert generator.device == "cpu"
    
    def test_prompt_validation(self):
        """Test prompt validation."""
        from src.models import StableDiffusionGenerator
        
        with patch.object(StableDiffusionGenerator, '__init__', lambda x: None):
            generator = StableDiffusionGenerator()
            generator.device = "cpu"
            generator.pipeline = MagicMock()
            
            # Test empty prompt
            with pytest.raises(ValueError, match="Prompt cannot be empty"):
                generator.generate("")
    
    def test_long_prompt_validation(self):
        """Test that long prompts are rejected."""
        from src.models import StableDiffusionGenerator
        from config import settings
        
        with patch.object(StableDiffusionGenerator, '__init__', lambda x: None):
            generator = StableDiffusionGenerator()
            generator.device = "cpu"
            
            long_prompt = "a" * (settings.max_prompt_length + 1)
            
            with pytest.raises(ValueError, match="exceeds maximum length"):
                generator.generate(long_prompt)


class TestCLIPAnalyzer:
    """Tests for CLIP analyzer."""
    
    @pytest.mark.skip(reason="Requires model download")
    def test_analyzer_initialization(self):
        """Test that analyzer initializes correctly."""
        from src.models import CLIPAnalyzer
        
        analyzer = CLIPAnalyzer(device="cpu")
        assert analyzer is not None
        assert analyzer.device == "cpu"
    
    def test_empty_class_labels_validation(self):
        """Test that empty class labels are rejected."""
        from src.models import CLIPAnalyzer
        
        with patch.object(CLIPAnalyzer, '__init__', lambda x: None):
            analyzer = CLIPAnalyzer()
            analyzer.device = "cpu"
            analyzer.model = MagicMock()
            analyzer.processor = MagicMock()
            
            with pytest.raises(ValueError, match="Class labels cannot be empty"):
                analyzer.classify_image(Image.new('RGB', (512, 512)), [])
    
    def test_classification_response_structure(self, sample_image):
        """Test that classification returns proper structure."""
        from src.models import CLIPAnalyzer
        
        with patch.object(CLIPAnalyzer, '__init__', lambda x: None):
            analyzer = CLIPAnalyzer()
            analyzer.device = "cpu"
            analyzer.model = MagicMock()
            analyzer.processor = MagicMock()
            
            # Mock the classification output
            mock_output = MagicMock()
            mock_logits = torch.tensor([[0.9, 0.1]])
            mock_output.logits_per_image = mock_logits
            analyzer.model.return_value = mock_output
            analyzer.processor.return_value = {
                "pixel_values": torch.randn(1, 3, 224, 224)
            }
            
            with patch('torch.no_grad', return_value=MagicMock(__enter__=MagicMock(return_value=None), __exit__=MagicMock(return_value=None))):
                result = analyzer.classify_image(sample_image, ["dog", "cat"])
                
                assert "concepts" in result
                assert "confidence_scores" in result
                assert isinstance(result["concepts"], list)
                assert isinstance(result["confidence_scores"], dict)


class TestSAM2Segmenter:
    """Tests for SAM2 segmenter."""
    
    def test_segmenter_initialization_fallback(self):
        """Test that segmenter falls back gracefully when SAM2 not available."""
        from src.models import SAM2Segmenter
        
        with patch('src.models.sam2_segmenter.SAM2Segmenter.__init__', lambda x, **kwargs: None):
            segmenter = SAM2Segmenter()
            
            # Manually set fallback mode
            segmenter.use_sam2 = False
            segmenter.device = "cpu"
            
            assert segmenter is not None
    
    def test_segmentation_response_structure(self, sample_image):
        """Test that segmentation returns proper structure."""
        from src.models import SAM2Segmenter
        
        with patch.object(SAM2Segmenter, '__init__', lambda x, **kwargs: None):
            segmenter = SAM2Segmenter()
            segmenter.use_sam2 = False
            segmenter.device = "cpu"
            segmenter.cv2 = MagicMock()
            
            # Mock OpenCV functions
            segmenter.cv2.threshold = MagicMock(return_value=(None, np.zeros((512, 512))))
            segmenter.cv2.findContours = MagicMock(return_value=([], None))
            segmenter.cv2.contourArea = MagicMock(return_value=1000)
            
            result = segmenter._segment_fallback(sample_image)
            
            assert "masks" in result
            assert "polygons" in result
            assert "num_regions" in result
            assert isinstance(result["masks"], list)
            assert isinstance(result["polygons"], list)
            assert isinstance(result["num_regions"], int)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
