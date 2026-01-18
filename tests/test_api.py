"""Integration tests for API endpoints."""
import pytest
import base64
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from PIL import Image
import numpy as np
from io import BytesIO


# Create sample test image
def create_test_image():
    """Create a sample test image as base64."""
    img_array = np.random.randint(0, 256, (256, 256, 3), dtype=np.uint8)
    image = Image.fromarray(img_array)
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    img_base64 = base64.b64encode(buffered.getvalue()).decode()
    return img_base64


@pytest.fixture
def client():
    """Create test client for FastAPI app."""
    # Import here to avoid loading models during test collection
    from main import app
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check_endpoint(self, client):
        """Test health check endpoint returns proper status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "device" in data
        assert "models_loaded" in data


class TestGenerateEndpoint:
    """Tests for image generation endpoint."""
    
    def test_generate_valid_request(self, client):
        """Test generate endpoint with valid request."""
        with patch('main.models') as mock_models:
            # Mock the models
            mock_generator = MagicMock()
            mock_analyzer = MagicMock()
            mock_segmenter = MagicMock()
            
            test_image = Image.new('RGB', (256, 256))
            mock_generator.generate.return_value = test_image
            
            mock_analyzer.analyze_image.return_value = {
                "concepts": ["landscape", "mountain"],
                "confidence_scores": {"landscape": 0.95, "mountain": 0.88}
            }
            
            mock_segmenter.segment.return_value = {
                "num_regions": 2,
                "polygons": [[[0, 0], [100, 0], [100, 100], [0, 100]]]
            }
            
            mock_models.__getitem__.side_effect = lambda x: {
                "generator": mock_generator,
                "analyzer": mock_analyzer,
                "segmenter": mock_segmenter,
            }.get(x)
            
            request_data = {
                "prompt": "A beautiful mountain landscape",
                "num_inference_steps": 50,
                "guidance_scale": 7.5,
                "height": 512,
                "width": 512,
            }
            
            response = client.post("/generate", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "request_id" in data
            assert "generated_image" in data
            assert "clip_analysis" in data
            assert "basic_segmentation" in data
    
    def test_generate_missing_prompt(self, client):
        """Test generate endpoint rejects request without prompt."""
        request_data = {
            "num_inference_steps": 50,
            "guidance_scale": 7.5,
        }
        
        response = client.post("/generate", json=request_data)
        assert response.status_code == 422  # Validation error
    
    def test_generate_invalid_guidance_scale(self, client):
        """Test generate endpoint validates guidance scale."""
        request_data = {
            "prompt": "A test image",
            "guidance_scale": 50.0,  # Out of range
        }
        
        response = client.post("/generate", json=request_data)
        assert response.status_code == 422  # Validation error


class TestAnalyzeEndpoint:
    """Tests for image analysis endpoint."""
    
    def test_analyze_valid_request(self, client):
        """Test analyze endpoint with valid image."""
        with patch('main.models') as mock_models:
            # Mock the models
            mock_analyzer = MagicMock()
            mock_segmenter = MagicMock()
            
            mock_analyzer.analyze_image.return_value = {
                "concepts": ["dog", "animal"],
                "confidence_scores": {"dog": 0.92, "animal": 0.88}
            }
            
            mock_segmenter.segment.return_value = {
                "num_regions": 1,
                "polygons": [[[0, 0], [256, 0], [256, 256], [0, 256]]]
            }
            
            mock_models.__getitem__.side_effect = lambda x: {
                "analyzer": mock_analyzer,
                "segmenter": mock_segmenter,
            }.get(x)
            
            request_data = {
                "image_base64": create_test_image()
            }
            
            response = client.post("/analyze", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "request_id" in data
            assert "clip_analysis" in data
            assert "segmentation" in data
    
    def test_analyze_invalid_image(self, client):
        """Test analyze endpoint rejects invalid base64."""
        request_data = {
            "image_base64": "invalid_base64_string"
        }
        
        response = client.post("/analyze", json=request_data)
        assert response.status_code == 400


class TestProbeEndpoint:
    """Tests for concept probing endpoint."""
    
    def test_probe_valid_request(self, client):
        """Test probe endpoint with valid request."""
        with patch('main.models') as mock_models:
            mock_analyzer = MagicMock()
            
            mock_analyzer.probe_concepts.return_value = {
                "concepts": ["dog", "cat", "person"],
                "confidence_scores": {
                    "dog": 0.85,
                    "cat": 0.12,
                    "person": 0.03
                }
            }
            
            mock_models.__getitem__.side_effect = lambda x: {
                "analyzer": mock_analyzer,
            }.get(x)
            
            request_data = {
                "image_base64": create_test_image(),
                "concepts": ["dog", "cat", "person"]
            }
            
            response = client.post("/probe", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "request_id" in data
            assert "global_analysis" in data
    
    def test_probe_empty_concepts(self, client):
        """Test probe endpoint rejects empty concepts list."""
        request_data = {
            "image_base64": create_test_image(),
            "concepts": []
        }
        
        response = client.post("/probe", json=request_data)
        assert response.status_code == 422


class TestSegmentEndpoint:
    """Tests for segmentation endpoint."""
    
    def test_segment_valid_request(self, client):
        """Test segment endpoint with valid image."""
        with patch('main.models') as mock_models:
            mock_segmenter = MagicMock()
            
            mock_segmenter.segment.return_value = {
                "num_regions": 2,
                "polygons": [
                    [[0, 0], [128, 0], [128, 128], [0, 128]],
                    [[128, 128], [256, 128], [256, 256], [128, 256]]
                ]
            }
            
            mock_models.__getitem__.side_effect = lambda x: {
                "segmenter": mock_segmenter,
            }.get(x)
            
            request_data = {
                "image_base64": create_test_image()
            }
            
            response = client.post("/segment", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "request_id" in data
            assert "segmentation" in data


class TestVisualizationEndpoint:
    """Tests for visualization endpoint."""
    
    def test_visualize_valid_request(self, client):
        """Test visualize endpoint."""
        with patch('main.models') as mock_models:
            mock_segmenter = MagicMock()
            
            mock_segmenter.segment.return_value = {
                "num_regions": 1,
                "polygons": [[[0, 0], [256, 0], [256, 256], [0, 256]]]
            }
            
            mock_models.__getitem__.side_effect = lambda x: {
                "segmenter": mock_segmenter,
            }.get(x)
            
            request_data = {
                "image_base64": create_test_image()
            }
            
            response = client.post("/visualize", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "request_id" in data
            assert "segmentation" in data


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
